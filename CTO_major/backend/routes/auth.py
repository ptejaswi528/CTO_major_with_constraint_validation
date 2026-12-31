from bson import ObjectId
from models.user import users_collection
from flask import Blueprint,request,jsonify
from flask_jwt_extended import create_access_token,jwt_required,get_jwt_identity
from models.user import create_user,find_user_by_email,find_user_by_id,verify_password
auth_bp=Blueprint('auth',__name__)
@auth_bp.route('/register', methods=['POST'])
def register():
    data=request.get_json()
    email=data.get('email')
    password=data.get('password')
    name=data.get('name',"")
    if not email or not password:
        return jsonify({"msg":"Email and password required"}),400
    user_id,error=create_user(email,password,name)
    if error:
        return jsonify({"msg":error}),400
    return jsonify({"msg":"User created successfully","user_id":user_id}),201
@auth_bp.route("/login",methods=["POST"])
def login():
    data=request.get_json()
    email=data.get("email")
    password=data.get("password")
    user=find_user_by_email(email)
    if not user or not verify_password(user["password"],password):
        return jsonify({"msg":"Invalid credentials"}),401
    access_token=create_access_token(identity=str(user["_id"]))
    return jsonify({
"access_token":access_token,
"user":{
    "id":str(user["_id"]),
    "email":user["email"],
    "name":user.get("name","")

}
    }),200
@auth_bp.route("/me",methods=["GET"])
@jwt_required()
def me():
    current_user_id=get_jwt_identity()
    user=find_user_by_id(current_user_id)
    if not user:
        return jsonify({"msg":"User not found"}),404
    return jsonify({
        "user":{
            "id":str(user["_id"]),
            "name":user.get("name",""),
            "email":user["email"]
        }
    }),200
