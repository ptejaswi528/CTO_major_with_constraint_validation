from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from config import Config
from routes.auth import auth_bp 
from flask import request
from graph.workflow import run_cto_workflow
from services.decision_simulator import simulate_project_decision
from services.constraint_consistency import validate_constraint_consistency
import json 
import io
from pathlib import Path
from flask import jsonify
from pypdf import PdfReader
from docx import Document
import os
import tempfile
import zipfile
import stat
from pathlib import PurePosixPath
import ast
import re
from services.llm_service import (analyze_repository_code,consolidate_repository_analysis,chat_with_cto)
from models.history import save_history, history_collection, serialize_history, get_history_item
from bson import ObjectId
app=Flask(__name__)
app.config.from_object(Config)
app.config["MAX_CONTENT_LENGTH"]=50*1024*1024
IGNORED_DIRS={
     ".git",
    "node_modules",
    "venv",
    ".venv",
    "__pycache__",
    "dist",
    "build",
    ".idea",
    ".vscode"
}
MAX_PROJECT_FILES=5000
MAX_EXTRACTED_SIZE=200*1024*1024
import os
from flask_cors import CORS

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://ai-9fvvsu4a7-ai-cto1.vercel.app",
    "https://ai-bixxfllt2-ai-cto1.vercel.app"
]

frontend_url = os.getenv("FRONTEND_URL")
if frontend_url:
    allowed_origins.extend(
        origin.strip() for origin in frontend_url.split(",")
    )

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": list(set(allowed_origins))
        }
    },
    supports_credentials=True,
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"]
)

jwt=JWTManager(app)
app.register_blueprint(auth_bp,url_prefix="/api/auth")

def _history_project_name(payload, fallback="Untitled project"):
    if not isinstance(payload, dict):
        return fallback
    requirements = payload.get("requirements") or {}
    if isinstance(requirements, dict) and requirements.get("project_name"):
        return str(requirements["project_name"])
    for key in ("project_name", "name", "repository_name"):
        if payload.get(key):
            return str(payload[key])
    return fallback

def detect_project_technologies(project_path, extracted_files):

    languages = {}
    dependencies = set()
    manifests = []

    # Detect programming languages from file extensions
    extension_map = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript (React)",
        ".ts": "TypeScript",
        ".tsx": "TypeScript (React)",
        ".java": "Java",
        ".go": "Go",
        ".cs": "C#",
        ".cpp": "C++",
        ".c": "C",
        ".php": "PHP",
        ".rb": "Ruby",
        ".rs": "Rust",
        ".swift": "Swift",
        ".kt": "Kotlin"
    }

    for file_path in extracted_files:
        extension = Path(file_path).suffix.lower()

        if extension in extension_map:
            language = extension_map[extension]
            languages[language] = languages.get(language, 0) + 1

    # Read dependency manifests
    for relative_path in extracted_files:

        filename = Path(relative_path).name.lower()
        full_path = project_path / relative_path

        try:
            if filename == "requirements.txt":

                manifests.append("requirements.txt")

                with open(full_path, "r", encoding="utf-8") as file:
                    for line in file:
                        line = line.split("#")[0].strip()

                        if line and not line.startswith(("-", "git+")):
                            dependency = re.split(
                                r"[<>=!~;\[]",
                                line
                            )[0].strip().lower()

                            if dependency:
                                dependencies.add(dependency)

            elif filename == "package.json":

                manifests.append("package.json")

                with open(full_path, "r", encoding="utf-8") as file:
                    package_data = json.load(file)

                for section in [
                    "dependencies",
                    "devDependencies"
                ]:
                    dependencies.update(
                        name.lower()
                        for name in package_data.get(section, {})
                    )

            elif filename == "go.mod":

                manifests.append("go.mod")

                with open(full_path, "r", encoding="utf-8") as file:
                    content = file.read()

                for match in re.findall(
                    r"^\s*([a-zA-Z0-9._/-]+)\s+v[\w.+-]+",
                    content,
                    re.MULTILINE
                ):
                    dependencies.add(match.lower())

            elif filename == "composer.json":

                manifests.append("composer.json")

                with open(full_path, "r", encoding="utf-8") as file:
                    package_data = json.load(file)

                for section in ["require", "require-dev"]:
                    dependencies.update(
                        name.lower()
                        for name in package_data.get(section, {})
                    )

            elif filename == "cargo.toml":

                manifests.append("Cargo.toml")

                with open(full_path, "r", encoding="utf-8") as file:
                    content = file.read()

                for match in re.findall(
                    r"^([a-zA-Z0-9_-]+)\s*=",
                    content,
                    re.MULTILINE
                ):
                    dependencies.add(match.lower())

        except Exception as e:
            print(
                f"[Technology Detection] Could not read "
                f"{relative_path}: {e}"
            )

    # Identify frameworks and technologies
    technology_map = {
        "flask": "Flask",
        "fastapi": "FastAPI",
        "django": "Django",
        "langgraph": "LangGraph",
        "langchain": "LangChain",
        "google-genai": "Google Gemini SDK",
        "google-generativeai": "Google Generative AI SDK",
        "pymongo": "MongoDB",
        "motor": "MongoDB",
        "react": "React",
        "react-dom": "React",
        "vite": "Vite",
        "next": "Next.js",
        "express": "Express.js",
        "axios": "Axios",
        "mongoose": "Mongoose",
        "typescript": "TypeScript",
        "spring-boot": "Spring Boot",
        "sqlalchemy": "SQLAlchemy",
        "psycopg": "PostgreSQL",
        "psycopg2": "PostgreSQL",
        "mysql-connector-python": "MySQL",
        "redis": "Redis"
    }

    detected_technologies = sorted({
        technology_map[dependency]
        for dependency in dependencies
        if dependency in technology_map
    })

    return {
        "programming_languages": languages,
        "detected_technologies": detected_technologies,
        "dependencies": sorted(dependencies),
        "dependency_manifests": manifests
    }
def extract_srs_text(file):
    filename=file.filename.lower()
    if filename.endswith(".pdf"):
        reader=PdfReader(file)
        text="\n".join(page.extract_text() or "" for page in reader.pages)
    elif filename.endswith(".docx"):
        document=Document(file)
        text="\n".join(
            paragraph.text for paragraph in document.paragraphs)
    else:
        raise ValueError("Only pdf and Docx files are supported")
    if not text.strip():
        raise ValueError("No readable text found in the uploaded document.")
    return text.strip()
def detect_project_technologies(project_path, extracted_files):

    languages = {}
    dependencies = set()
    manifests = []

    # Detect programming languages from file extensions
    extension_map = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript (React)",
        ".ts": "TypeScript",
        ".tsx": "TypeScript (React)",
        ".java": "Java",
        ".go": "Go",
        ".cs": "C#",
        ".cpp": "C++",
        ".c": "C",
        ".php": "PHP",
        ".rb": "Ruby",
        ".rs": "Rust",
        ".swift": "Swift",
        ".kt": "Kotlin"
    }

    for file_path in extracted_files:
        extension = Path(file_path).suffix.lower()

        if extension in extension_map:
            language = extension_map[extension]
            languages[language] = languages.get(language, 0) + 1

    # Read dependency manifests
    for relative_path in extracted_files:

        filename = Path(relative_path).name.lower()
        full_path = project_path / relative_path

        try:
            if filename == "requirements.txt":

                manifests.append("requirements.txt")

                with open(full_path, "r", encoding="utf-8") as file:
                    for line in file:
                        line = line.split("#")[0].strip()

                        if line and not line.startswith(("-", "git+")):
                            dependency = re.split(
                                r"[<>=!~;\[]",
                                line
                            )[0].strip().lower()

                            if dependency:
                                dependencies.add(dependency)

            elif filename == "package.json":

                manifests.append("package.json")

                with open(full_path, "r", encoding="utf-8") as file:
                    package_data = json.load(file)

                for section in [
                    "dependencies",
                    "devDependencies"
                ]:
                    dependencies.update(
                        name.lower()
                        for name in package_data.get(section, {})
                    )

            elif filename == "go.mod":

                manifests.append("go.mod")

                with open(full_path, "r", encoding="utf-8") as file:
                    content = file.read()

                for match in re.findall(
                    r"^\s*([a-zA-Z0-9._/-]+)\s+v[\w.+-]+",
                    content,
                    re.MULTILINE
                ):
                    dependencies.add(match.lower())

            elif filename == "composer.json":

                manifests.append("composer.json")

                with open(full_path, "r", encoding="utf-8") as file:
                    package_data = json.load(file)

                for section in ["require", "require-dev"]:
                    dependencies.update(
                        name.lower()
                        for name in package_data.get(section, {})
                    )

            elif filename == "cargo.toml":

                manifests.append("Cargo.toml")

                with open(full_path, "r", encoding="utf-8") as file:
                    content = file.read()

                for match in re.findall(
                    r"^([a-zA-Z0-9_-]+)\s*=",
                    content,
                    re.MULTILINE
                ):
                    dependencies.add(match.lower())

        except Exception as e:
            print(
                f"[Technology Detection] Could not read "
                f"{relative_path}: {e}"
            )

    # Identify frameworks and technologies
    technology_map = {
        "flask": "Flask",
        "fastapi": "FastAPI",
        "django": "Django",
        "langgraph": "LangGraph",
        "langchain": "LangChain",
        "google-genai": "Google Gemini SDK",
        "google-generativeai": "Google Generative AI SDK",
        "pymongo": "MongoDB",
        "motor": "MongoDB",
        "react": "React",
        "react-dom": "React",
        "vite": "Vite",
        "next": "Next.js",
        "express": "Express.js",
        "axios": "Axios",
        "mongoose": "Mongoose",
        "typescript": "TypeScript",
        "spring-boot": "Spring Boot",
        "sqlalchemy": "SQLAlchemy",
        "psycopg": "PostgreSQL",
        "psycopg2": "PostgreSQL",
        "mysql-connector-python": "MySQL",
        "redis": "Redis"
    }

    detected_technologies = sorted({
        technology_map[dependency]
        for dependency in dependencies
        if dependency in technology_map
    })
    return {
    "programming_languages": languages,
    "detected_technologies": detected_technologies,
    "dependencies": sorted(dependencies),
    "dependency_manifests": manifests
}

def analyze_source_code(project_path, extracted_files):

    source_extensions = {
        ".py", ".js", ".jsx", ".ts", ".tsx"
    }

    # Remove duplicate file paths
    extracted_files = list(dict.fromkeys(
        str(PurePosixPath(path))
        for path in extracted_files
    ))

    source_analysis = {
        "total_source_files": 0,
        "total_lines": 0,
        "modules": [],
        "functions": [],
        "classes": [],
        "imports": [],
        "api_endpoints": [],
        "code_markers": [],
        "parse_errors": [],
        "production_files": [],
        "test_files": [],
        "module_dependencies": [],
        "dependency_graph": {
            "nodes": [],
            "edges": []
        }
    }

    # Analyze each source file
    for relative_path in extracted_files:

        extension = Path(relative_path).suffix.lower()

        if extension not in source_extensions:
            continue

        full_path = project_path / relative_path

        try:
            if full_path.stat().st_size > 200_000:
                continue

            with open(
                full_path,
                "r",
                encoding="utf-8",
                errors="replace"
            ) as file:
                code = file.read()

            source_analysis["total_source_files"] += 1
            source_analysis["total_lines"] += len(code.splitlines())

            file_name = Path(relative_path).name.lower()
            path_parts = PurePosixPath(relative_path).parts

            is_test_file = (
                file_name.startswith("test_")
                or file_name.endswith((
                    "_test.py",
                    ".test.js",
                    ".test.jsx",
                    ".test.ts",
                    ".test.tsx",
                    ".spec.js",
                    ".spec.jsx",
                    ".spec.ts",
                    ".spec.tsx"
                ))
                or any(
                    part.lower() in {"test", "tests"}
                    for part in path_parts
                )
            )

            module_info = {
                "file": relative_path,
                "language": extension,
                "is_test_file": is_test_file,
                "functions": [],
                "classes": [],
                "imports": []
            }

            # Python source analysis
            if extension == ".py":

                try:
                    tree = ast.parse(code)

                    for node in ast.walk(tree):

                        if isinstance(
                            node,
                            (ast.FunctionDef, ast.AsyncFunctionDef)
                        ):
                            module_info["functions"].append(node.name)

                            # Flask-style API endpoint detection
                            for decorator in node.decorator_list:

                                if isinstance(decorator, ast.Call):
                                    func = decorator.func

                                    if (
                                        isinstance(func, ast.Attribute)
                                        and func.attr == "route"
                                    ):
                                        if decorator.args:
                                            path = decorator.args[0]

                                            if isinstance(path, ast.Constant):
                                                methods = ["GET"]

                                                for keyword in decorator.keywords:
                                                    if (
                                                        keyword.arg == "methods"
                                                        and isinstance(
                                                            keyword.value,
                                                            (ast.List, ast.Tuple)
                                                        )
                                                    ):
                                                        methods = [
                                                            item.value
                                                            for item in keyword.value.elts
                                                            if isinstance(
                                                                item,
                                                                ast.Constant
                                                            )
                                                        ]

                                                source_analysis["api_endpoints"].append({
                                                    "file": relative_path,
                                                    "function": node.name,
                                                    "path": path.value,
                                                    "methods": methods
                                                })

                        elif isinstance(node, ast.ClassDef):
                            module_info["classes"].append(node.name)

                        elif isinstance(node, ast.Import):
                            for name in node.names:
                                module_info["imports"].append(name.name)

                        elif isinstance(node, ast.ImportFrom):
                            if node.module:
                                module_info["imports"].append(node.module)

                except SyntaxError as error:
                    source_analysis["parse_errors"].append({
                        "file": relative_path,
                        "error": str(error)
                    })

            # JavaScript / TypeScript source analysis
            else:

                module_info["functions"] = re.findall(
                    r"(?:function\s+|const\s+|let\s+|var\s+)"
                    r"([A-Za-z_$][\w$]*)\s*(?:=\s*)?"
                    r"(?:async\s*)?\(",
                    code
                )

                module_info["classes"] = re.findall(
                    r"class\s+([A-Za-z_$][\w$]*)",
                    code
                )

                module_info["imports"] = re.findall(
                    r"""(?:import\s+.*?\s+from\s+|import\s+)["']([^"']+)["']""",
                    code,
                    re.VERBOSE
                )

                # Detect common API route declarations
                endpoint_pattern = (
                    r"""(?:app|router)\.(get|post|put|patch|delete)"""
                    r"""\s*\(\s*["']([^"']+)["']"""
                )

                matches = re.findall(
                    endpoint_pattern,
                    code,
                    re.IGNORECASE | re.VERBOSE
                )

                for method, path in matches:
                    source_analysis["api_endpoints"].append({
                        "file": relative_path,
                        "method": method.upper(),
                        "path": path
                    })

            # Collect TODO and FIXME markers
            for line_number, line in enumerate(
                code.splitlines(),
                start=1
            ):
                if "TODO" in line or "FIXME" in line:
                    source_analysis["code_markers"].append({
                        "file": relative_path,
                        "line": line_number,
                        "marker": line.strip()[:200]
                    })

            # Remove duplicates from module details
            module_info["functions"] = sorted(
                set(module_info["functions"])
            )

            module_info["classes"] = sorted(
                set(module_info["classes"])
            )

            module_info["imports"] = sorted(
                set(module_info["imports"])
            )

            # Update global analysis
            source_analysis["functions"].extend(
                module_info["functions"]
            )

            source_analysis["classes"].extend(
                module_info["classes"]
            )

            source_analysis["imports"].extend(
                module_info["imports"]
            )

            # IMPORTANT: Store and classify every module INSIDE the loop
            source_analysis["modules"].append(module_info)

            if is_test_file:
                source_analysis["test_files"].append(relative_path)
            else:
                source_analysis["production_files"].append(relative_path)

        except Exception as error:
            source_analysis["parse_errors"].append({
                "file": relative_path,
                "error": str(error)
            })

    # Remove duplicate global function, class and import names
    source_analysis["functions"] = sorted(
        set(source_analysis["functions"])
    )

    source_analysis["classes"] = sorted(
        set(source_analysis["classes"])
    )

    source_analysis["imports"] = sorted(
        set(source_analysis["imports"])
    )

    # Build internal module dependency graph
    available_files = set(extracted_files)

    python_roots = [
        str(PurePosixPath(path).parent)
        for path in available_files
        if PurePosixPath(path).name == "app.py"
    ]

    def resolve_python_import(import_name):

        module_path = import_name.replace(".", "/")
        roots = python_roots + [""]

        for root in roots:

            base = PurePosixPath(root) / module_path

            candidates = [
                str(base) + ".py",
                str(base / "__init__.py")
            ]

            for candidate in candidates:
                if candidate in available_files:
                    return candidate

        return None

    def resolve_js_import(source_file, import_name):

        if not import_name.startswith("."):
            return None

        parent = PurePosixPath(source_file).parent

        resolved = os.path.normpath(
            str(parent / import_name)
        ).replace("\\", "/")

        candidates = [
            resolved,
            resolved + ".js",
            resolved + ".jsx",
            resolved + ".ts",
            resolved + ".tsx",
            resolved + ".py",
            resolved + "/index.js",
            resolved + "/index.jsx",
            resolved + "/index.ts",
            resolved + "/index.tsx"
        ]

        for candidate in candidates:
            if candidate in available_files:
                return candidate

        return None

    # Create graph nodes and dependency edges
    for module in source_analysis["modules"]:

        source_file = module["file"]

        source_analysis["dependency_graph"]["nodes"].append({
            "id": source_file,
            "label": PurePosixPath(source_file).name,
            "type": (
                "test"
                if module["is_test_file"]
                else "production"
            )
        })

        for imported_module in module["imports"]:

            target_file = None

            if module["language"] == ".py":
                target_file = resolve_python_import(
                    imported_module
                )

            elif module["language"] in {
                ".js", ".jsx", ".ts", ".tsx"
            }:
                target_file = resolve_js_import(
                    source_file,
                    imported_module
                )

            if target_file and target_file != source_file:

                source_analysis["module_dependencies"].append({
                    "source": source_file,
                    "target": target_file,
                    "import": imported_module
                })

    # Remove duplicate dependency relationships
    unique_dependencies = {}

    for dependency in source_analysis["module_dependencies"]:

        key = (
            dependency["source"],
            dependency["target"]
        )

        unique_dependencies[key] = dependency

    source_analysis["module_dependencies"] = list(
        unique_dependencies.values()
    )

    source_analysis["dependency_graph"]["edges"] = [
        {
            "source": dependency["source"],
            "target": dependency["target"]
        }
        for dependency in source_analysis["module_dependencies"]
    ]

    # Final counts
    source_analysis["production_file_count"] = len(
        source_analysis["production_files"]
    )

    source_analysis["test_file_count"] = len(
        source_analysis["test_files"]
    )

    return source_analysis


def generate_repository_diagrams(source_analysis, technology_analysis):
    """Build diagrams from the uploaded repository's detected files and imports."""
    modules = source_analysis.get("modules", []) or []
    dependencies = source_analysis.get("module_dependencies", []) or []
    selected = modules[:18]
    selected_paths = {item.get("file", "") for item in selected}

    def node_id(path, index):
        return f"M{index}"

    ids = {item.get("file", ""): node_id(item.get("file", ""), i + 1)
           for i, item in enumerate(selected)}
    lines = ["flowchart LR", "  subgraph SourceModules[\"Detected source modules\"]"]
    for path, mid in ids.items():
        label = PurePosixPath(path).name.replace('"', "'")
        lines.append(f'    {mid}["{label}"]')
    lines.append("  end")
    for edge in dependencies:
        source, target = edge.get("source"), edge.get("target")
        if source in ids and target in ids:
            lines.append(f"  {ids[source]} --> {ids[target]}")
    if len(lines) <= 3:
        lines.append('  Empty["No resolvable internal imports detected"]')
    module_diagram = "\n".join(lines)

    languages = technology_analysis.get("programming_languages", {}) or {}
    technologies = technology_analysis.get("detected_technologies", []) or []
    stack_lines = ["flowchart TB", '  Project["Uploaded Project"]']
    for i, (language, count) in enumerate(list(languages.items())[:8]):
        lid = f"L{i+1}"
        safe = str(language).replace('"', "'")
        stack_lines.append(f'  Project --> {lid}["{safe}: {count} files"]')
    for i, technology in enumerate(technologies[:12]):
        tid = f"T{i+1}"
        safe = str(technology).replace('"', "'")
        stack_lines.append(f'  Project --> {tid}["{safe}"]')
    if len(stack_lines) == 2:
        stack_lines.append('  Project --> Unknown["No technology manifests detected"]')

    # A high-level architecture view grounded in the detected stack and file inventory.
    architecture_lines = ["flowchart TB", '  User["User / Client"]']
    frontend = [name for name in technologies if name.lower() in {"react", "next.js", "vite"}]
    backend = [name for name in technologies if name.lower() in {"flask", "fastapi", "django", "express.js", "spring boot"}]
    databases = [name for name in technologies if name.lower() in {"mongodb", "postgresql", "mysql", "redis"}]
    architecture_lines.append('  subgraph App["Detected application stack"]')
    if frontend:
        architecture_lines.append('    UI["' + " + ".join(frontend[:3]).replace('"', "'") + '"]')
    if backend:
        architecture_lines.append('    API["' + " + ".join(backend[:3]).replace('"', "'") + '"]')
    if not frontend and not backend:
        architecture_lines.append('    Code["' + str(len(modules)) + ' detected source modules"]')
    architecture_lines.append("  end")
    if frontend and backend:
        architecture_lines.append("  User --> UI --> API")
    elif frontend:
        architecture_lines.append("  User --> UI")
    elif backend:
        architecture_lines.append("  User --> API")
    else:
        architecture_lines.append("  User --> Code")
    if databases:
        architecture_lines.append('  API --> DB["' + " + ".join(databases[:3]).replace('"', "'") + '"]')
    else:
        architecture_lines.append('  App --> Storage["Storage layer not identified from manifests"]')

    return {
        "system_architecture": "\n".join(architecture_lines),
        "module_dependency_diagram": module_diagram,
        "technology_stack_diagram": "\n".join(stack_lines),
        "diagram_scope": "Generated from detected repository technologies, source modules and resolvable internal imports."
    }


def inspect_project_zip(uploaded_file):
    with tempfile.TemporaryDirectory() as temp_dir:

        extract_path = Path(temp_dir)

        try:
            with zipfile.ZipFile(uploaded_file) as archive:

                entries = archive.infolist()

                if len(entries) > MAX_PROJECT_FILES:
                    raise ValueError("Project contains too many files")

                total_size = sum(
                    entry.file_size for entry in entries
                )

                if total_size > MAX_EXTRACTED_SIZE:
                    raise ValueError(
                        "Extracted project size exceeds 200MB."
                    )

                extracted_files = []

                for entry in entries:

                    original_name = entry.filename
                    normalized_name = original_name.replace("\\", "/")
                    relative_path = PurePosixPath(normalized_name)

                    if (
                        relative_path.is_absolute()
                        or ".." in relative_path.parts
                        or (
                            relative_path.parts
                            and ":" in relative_path.parts[0]
                        )
                    ):
                        raise ValueError(
                            "Unsafe file path detected in ZIP"
                        )

                    if not relative_path.parts:
                        continue

                    if any(
                        part in IGNORED_DIRS
                        for part in relative_path.parts
                    ):
                        continue

                    unix_mode = entry.external_attr >> 16

                    if stat.S_ISLNK(unix_mode):
                        raise ValueError(
                            "Symbolic links are not allowed"
                        )

                    if entry.is_dir():
                        continue

                    destination = extract_path.joinpath(
                        *relative_path.parts
                    )

                    destination.parent.mkdir(
                        parents=True,
                        exist_ok=True
                    )

                    with archive.open(entry) as source:
                        with open(destination, "wb") as target:
                            target.write(source.read())

                    extracted_files.append(str(relative_path))

        except zipfile.BadZipFile:
            raise ValueError(
                "Uploaded file is not a valid ZIP archive"
            )

        # Remove duplicate paths
        extracted_files = list(dict.fromkeys(extracted_files))

        if not extracted_files:
            raise ValueError(
                "No project files found in the ZIP."
            )

        # --------------------------------------------------
        # BUILD PROJECT STRUCTURE
        # --------------------------------------------------

        tree = {}

        for file_path in extracted_files:

            parts = PurePosixPath(file_path).parts
            current = tree

            for index, part in enumerate(parts):

                if index == len(parts) - 1:
                    current[part] = {"type": "file"}

                else:
                    current = current.setdefault(
                        part,
                        {
                            "type": "folder",
                            "children": {}
                        }
                    )["children"]

        # --------------------------------------------------
        # TECHNOLOGY DETECTION
        # --------------------------------------------------

        technology_analysis = detect_project_technologies(
            extract_path,
            extracted_files
        )

        # --------------------------------------------------
        # STATIC SOURCE CODE ANALYSIS
        # --------------------------------------------------

        source_analysis = analyze_source_code(
            extract_path,
            extracted_files
        )

        # --------------------------------------------------
        # PREPARE SOURCE FILES FOR GEMINI
        # --------------------------------------------------

        source_extensions = {
            ".py",
            ".js",
            ".jsx",
            ".ts",
            ".tsx",
            ".java",
            ".go",
            ".php",
            ".cs",
            ".cpp",
            ".c"
        }

        sensitive_names = {
            ".env",
            ".env.local",
            ".env.production",
            "credentials.json",
            "secrets.json",
            "id_rsa",
            "id_ed25519"
        }

        candidate_files = []

        for file_path in extracted_files:

            path = PurePosixPath(file_path)
            filename = path.name.lower()

            if path.suffix.lower() not in source_extensions:
                continue

            if filename in sensitive_names:
                continue

            if filename.endswith((".pem", ".key", ".p12", ".pfx")):
                continue

            candidate_files.append(file_path)

        # Prioritise important entry-point files.
        priority_names = {
            "app.py",
            "main.py",
            "index.py",
            "server.py",
            "index.js",
            "index.jsx",
            "main.jsx",
            "app.jsx",
            "app.js",
            "server.js",
            "main.ts",
            "app.ts"
        }

        candidate_files.sort(
            key=lambda path: (
                PurePosixPath(path).name.lower()
                not in priority_names,
                path.lower()
            )
        )

        selected_files = []
        source_files = []
        total_source_bytes = 0

        MAX_AI_SOURCE_FILES = 25
        MAX_AI_TOTAL_BYTES = 120000

        for file_path in candidate_files:

            if len(source_files) >= MAX_AI_SOURCE_FILES:
                break

            full_path = extract_path.joinpath(
                *PurePosixPath(file_path).parts
            )

            try:
                file_size = full_path.stat().st_size

                if file_size > 50000:
                    continue

                if total_source_bytes + file_size > MAX_AI_TOTAL_BYTES:
                    continue

                content = full_path.read_text(
                    encoding="utf-8",
                    errors="replace"
                )

                if not content.strip():
                    continue

                source_files.append({
                    "file": file_path,
                    "content": content
                })

                selected_files.append(file_path)
                total_source_bytes += file_size

            except (OSError, UnicodeError) as e:
                print(
                    f"Could not read {file_path}: {e}"
                )

        # --------------------------------------------------
        # GEMINI AI CODE ANALYSIS
        # --------------------------------------------------

        ai_code_analysis = {
            "analysis_status": "skipped",
            "message": "No eligible source files found."
        }

        if source_files:

            try:
                ai_code_analysis = analyze_repository_code(
                    source_files
                )

                ai_code_analysis["files_available"] = len(
                    candidate_files
                )

                ai_code_analysis["files_submitted"] = len(
                    source_files
                )

                ai_code_analysis["review_scope"] = (
                    "Sampled source files, not the entire repository."
                )

                ai_code_analysis["analyzed_files"] = selected_files

            except Exception as e:

                print(
                    "[AI Repository Analysis Error]",
                    str(e)
                )

                ai_code_analysis = {
                    "analysis_status": "failed",
                    "message": (
                        "Static inspection completed, "
                        "but AI code analysis failed."
                    )
                }

        # --------------------------------------------------
        # FINAL RESPONSE
        # --------------------------------------------------
        repository_health_report=None
        if ai_code_analysis.get("analysis_status")=="completed":
            repository_health_report=consolidate_repository_analysis(
                ai_code_analysis,source_analysis,source_files
            )
        repository_diagrams = generate_repository_diagrams(
            source_analysis, technology_analysis
        )
        return {
            "total_files": len(extracted_files),

            "files": extracted_files,

            "project_structure": tree,

            "technology_analysis": technology_analysis,

            "source_analysis": source_analysis,

            "ai_code_analysis": ai_code_analysis,
            "repository_health_report": repository_health_report,
            "diagrams": repository_diagrams
        }
    

@app.route("/")
def home():
    return {"msg":"Auth API is running"}
@app.route("/api/diagrams",methods=["GET"])
def get_diagrams():
    base_dir=Path(__file__).resolve().parent 
    files={
        "architecture": "generated_diagrams.json",
        "er_diagram": "generated_er_diagram.json"
    }
    results={}
    try:
        for key,filename in files.items():
            file_path=base_dir/filename 
            if not file_path.exists():
                return jsonify({
                "error":f"{filename} not found. Generate it first."
                }),404
            with open(file_path,"r",encoding="utf-8") as file:
                results[key]=json.load(file)
        return jsonify(results),200
    except Exception as e:
        return jsonify({"error":str(e)}),500
@app.route("/api/cto/analyze",methods=["POST"])
@jwt_required()
def analyze_project():
    try:
        data=request.get_json() 
        if not data:
            return jsonify({"error":"Request body is required"}),400 
        srs_text=data.get("srs_text","").strip()
        developers=data.get("developers",[])
        project_constraints = {
            "budget": data.get("budget"),
            "currency": data.get("currency", "INR"),
            "deadline_days": data.get("deadline_days"),
            "team_size": data.get("team_size")
        }
        if not srs_text:
            return jsonify({"error":"SRS text is required"}),400
        consistency = validate_constraint_consistency(srs_text, project_constraints)
        if not consistency["is_consistent"]:
            return jsonify({
                "error": "Project constraint conflicts detected. Resolve the differences and submit again.",
                "code": "CONSTRAINT_CONFLICT",
                "constraint_conflicts": consistency["conflicts"],
                "extracted_constraints": consistency["extracted_constraints"]
            }), 409
        project_constraints = consistency["effective_constraints"]
        result=run_cto_workflow(
            srs_text,
            developers=developers,
            project_constraints=project_constraints
        )
        if result.get("execution_status")!="planning_completed":
            return jsonify({
                "error":"CTO workflow failed",
                "details":result.get("errors",[])
            }),500
        response_data = {
             "message": "CTO analysis completed successfully",
            "requirements": result.get("requirements"),
            "validation_result": result.get("validation_result"),
            "technology_discovery": result.get("technology_discovery"),
            "technology_rankings": result.get("technology_rankings"),
            "project_plan": result.get("project_plan"),
            "project_assessment": result.get("project_assessment"),
            "execution_status": result.get("execution_status"),
            "architecture": result.get("architecture"),
            "database_schema": result.get("database_schema"),
            "diagrams": result.get("diagrams")
        }
        history_payload = {**response_data, "source_document": {"type": "typed_text", "text": srs_text[:1000000], "truncated": len(srs_text) > 1000000}}
        history_id = save_history(get_jwt_identity(), "srs_analysis", _history_project_name(response_data), "Requirements analysis", history_payload, f"{len((response_data.get('requirements') or {}).get('functional_requirements') or [])} functional requirements analysed.")
        response_data["history_id"] = history_id
        return jsonify(response_data), 200
    except Exception as e:
        return jsonify({"error":str(e)}),500
@app.route("/api/cto/analyze-upload", methods=["POST"])
@jwt_required()
def analyze_uploaded_srs():
    """Extract a PDF/DOCX SRS and run the same CTO workflow as text input."""
    try:
        uploaded_file = request.files.get("file")
        if not uploaded_file or not uploaded_file.filename:
            return jsonify({"error": "Please select an SRS PDF or DOCX file."}), 400

        filename = uploaded_file.filename.lower()
        if not (filename.endswith(".pdf") or filename.endswith(".docx")):
            return jsonify({"error": "Only PDF and DOCX SRS files are supported."}), 400

        srs_text = extract_srs_text(uploaded_file)
        project_constraints = {
            "budget": request.form.get("budget"),
            "currency": request.form.get("currency", "INR"),
            "deadline_days": request.form.get("deadline_days"),
            "team_size": request.form.get("team_size")
        }
        consistency = validate_constraint_consistency(srs_text, project_constraints)
        if not consistency["is_consistent"]:
            return jsonify({
                "error": "Project constraint conflicts detected. Resolve the differences and submit again.",
                "code": "CONSTRAINT_CONFLICT",
                "constraint_conflicts": consistency["conflicts"],
                "extracted_constraints": consistency["extracted_constraints"]
            }), 409
        project_constraints = consistency["effective_constraints"]
        result = run_cto_workflow(srs_text, developers=[], project_constraints=project_constraints)
        if result.get("execution_status") != "planning_completed":
            return jsonify({
                "error": "CTO workflow failed",
                "details": result.get("errors", [])
            }), 500

        response_data = {
            "message": "SRS uploaded and analyzed successfully",
            "requirements": result.get("requirements"),
            "validation_result": result.get("validation_result"),
            "technology_discovery": result.get("technology_discovery"),
            "technology_rankings": result.get("technology_rankings"),
            "project_plan": result.get("project_plan"),
            "project_assessment": result.get("project_assessment"),
            "execution_status": result.get("execution_status"),
            "architecture": result.get("architecture"),
            "database_schema": result.get("database_schema"),
            "diagrams": result.get("diagrams")
        }
        history_payload = {**response_data, "source_document": {"type": "uploaded_document", "filename": uploaded_file.filename, "extracted_text": srs_text[:1000000], "truncated": len(srs_text) > 1000000}}
        history_id = save_history(get_jwt_identity(), "srs_analysis", _history_project_name(response_data), f"SRS upload · {uploaded_file.filename}", history_payload, f"Analysed uploaded document: {uploaded_file.filename}")
        response_data["history_id"] = history_id
        return jsonify(response_data), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        print("[SRS Upload Analysis Error]", str(e))
        return jsonify({"error": "SRS analysis failed. Check the backend log for details."}), 500

@app.route("/api/project/inspect", methods=["POST"])
@jwt_required()
def inspect_project():

    try:
        uploaded_file = request.files.get("file")
        folder_files = request.files.getlist("files")

        if uploaded_file and uploaded_file.filename:
            if not uploaded_file.filename.lower().endswith(".zip"):
                return jsonify({
                    "error": "Please upload a ZIP file or choose a project folder."
                }), 400
            project_archive = uploaded_file
        elif folder_files:
            if len(folder_files) > MAX_PROJECT_FILES:
                return jsonify({"error": "Project folder contains too many files."}), 400
            memory_zip = io.BytesIO()
            total_upload_size = 0
            with zipfile.ZipFile(memory_zip, "w", zipfile.ZIP_DEFLATED) as archive:
                for folder_file in folder_files:
                    relative_name = (folder_file.filename or "").replace("\\", "/")
                    relative_path = PurePosixPath(relative_name)
                    if (not relative_name or relative_path.is_absolute()
                            or ".." in relative_path.parts
                            or (relative_path.parts and ":" in relative_path.parts[0])):
                        continue
                    content = folder_file.read()
                    total_upload_size += len(content)
                    if total_upload_size > MAX_EXTRACTED_SIZE:
                        return jsonify({"error": "Selected folder exceeds the 200 MB extracted size limit."}), 413
                    archive.writestr(str(relative_path), content)
            memory_zip.seek(0)
            project_archive = memory_zip
        else:
            return jsonify({
                "error": "Choose a project ZIP or select a project folder."
            }), 400

        result = inspect_project_zip(project_archive)

        upload_name = getattr(uploaded_file, "filename", "") if uploaded_file else ""
        folder_root = (folder_files[0].filename or "").replace("\\", "/").split("/")[0] if folder_files else ""
        project_name = result.get("project_name") or result.get("repository_name") or (Path(upload_name).stem if upload_name else folder_root or "Uploaded project folder")
        history_id = save_history(get_jwt_identity(), "repository_analysis", project_name, "Repository inspection", result, "Source code, dependencies, architecture and quality inspection completed.")
        return jsonify({
            "message": "Project uploaded and inspected successfully.",
            "project_analysis": result,
            "history_id": history_id
        }), 200

    except ValueError as e:
        return jsonify({
            "error": str(e)
        }), 400

    except Exception as e:
        print("[Project Inspection Error]", str(e))

        return jsonify({
            "error": "Project inspection failed.",
            "details": str(e)
        }), 500
@app.route("/api/cto/simulate",methods=["POST"])
@jwt_required()
def simulate_decision():
    try:
        data=request.get_json()
        if not data:
            return jsonify({
                "error":"Request body is required"

            }),400
        baseline=data.get("baseline")
        constraints=data.get("constraints",{})
        if not baseline:
            return jsonify({
                "error":"Baseline CTO analysis is required"
            }),400 
        simulation_result=simulate_project_decision(
            baseline,
            constraints 
        )
        project_name = _history_project_name(baseline)
        history_id = save_history(get_jwt_identity(), "simulation", project_name, "What-if simulation", simulation_result, "Scenario simulation and revised project plan generated.")
        return jsonify({
            "message":"What-if simulation completed",
            "simulation":simulation_result,
            "history_id": history_id
        }),200
    except ValueError as e:
        return jsonify({
            "error":str(e)
        }),400
    except Exception as e:
        print("[Decision Simulator Error]",str(e))
        return jsonify({
            "error":"Decision simulation failed",
            "details":str(e)
        }),500

@app.route("/api/cto/chat", methods=["POST"])
@jwt_required()
def cto_chat():
    try:
        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "error": "Request body is required."
            }), 400

        message = data.get("message", "")
        history = data.get("history", [])
        project_context = data.get("project_context", {})

        if not isinstance(message, str) or not message.strip():
            return jsonify({
                "error": "Please enter a message."
            }), 400

        if not isinstance(history, list):
            return jsonify({
                "error": "Chat history must be a list."
            }), 400

        if not isinstance(project_context, dict):
            return jsonify({
                "error": "Project context must be an object."
            }), 400

        reply = chat_with_cto(
            message=message,
            history=history[-10:],
            project_context=project_context
        )

        conversation_id = data.get("conversation_id")
        chat_messages = (history if isinstance(history, list) else []) + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": reply},
        ]
        project_name = _history_project_name(project_context.get("srs_analysis") or {}, "CTO conversation")
        history_id = save_history(get_jwt_identity(), "cto_chat", project_name, "CTO chat conversation", {"messages": chat_messages, "project_context": project_context, "conversation_id": conversation_id}, f"{len([m for m in chat_messages if m.get('role') == 'user'])} messages exchanged.", event_id=(f"chat:{conversation_id}" if conversation_id else None))
        return jsonify({
            "message": "CTO response generated successfully.",
            "reply": reply,
            "history_id": history_id
        }), 200

    except ValueError as e:
        return jsonify({
            "error": str(e)
        }), 400

    except Exception as e:
        print("[CTO Chat Error]", str(e))

        return jsonify({
            "error": "The CTO chatbot could not generate a response."
        }), 500

@app.route("/api/cto/history", methods=["GET"])
@jwt_required()
def list_cto_history():
    try:
        user_id = str(get_jwt_identity())
        docs = list(history_collection.find({"user_id": user_id}).sort("updated_at", -1).limit(500))
        return jsonify({"items": [serialize_history(item) for item in docs]}), 200
    except Exception as e:
        print("[History List Error]", str(e))
        return jsonify({"error": "Unable to load activity history."}), 500


@app.route("/api/cto/history/<history_id>", methods=["GET"])
@jwt_required()
def read_cto_history_item(history_id):
    item = get_history_item(get_jwt_identity(), history_id)
    if not item:
        return jsonify({"error": "History item not found."}), 404
    return jsonify(serialize_history(item, include_payload=True)), 200


@app.route("/api/cto/history/<history_id>", methods=["DELETE"])
@jwt_required()
def delete_cto_history_item(history_id):
    try:
        result = history_collection.delete_one({"_id": ObjectId(history_id), "user_id": str(get_jwt_identity())})
    except Exception:
        return jsonify({"error": "Invalid history item."}), 400
    if not result.deleted_count:
        return jsonify({"error": "History item not found."}), 404
    return jsonify({"message": "History item deleted."}), 200


if __name__=="__main__":
    app.run(debug=True,port=5000)