import React from "react";
import DiagramViewer from "./DiagramViewer";

const sampleDiagram = `
erDiagram
    users ||--|| students : "is"
    students ||--o{ marks : "has"

    users {
        UUID user_id PK
        VARCHAR username
        VARCHAR email
    }

    students {
        UUID student_id PK
        VARCHAR full_name
    }

    marks {
        SERIAL mark_id PK
        UUID student_id FK
        DECIMAL score
    }
`;

export default function DiagramTest() {
  return (
    <div style={{ padding: "30px" }}>
      <h1>AI CTO - ER Diagram Preview</h1>
      <DiagramViewer chart={sampleDiagram} />
    </div>
  );
}
