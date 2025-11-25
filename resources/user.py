from flask.views import MethodView
from flask_jwt_extended import create_access_token, jwt_required
from flask_smorest import Blueprint, abort
from passlib.hash import pbkdf2_sha256
from models import UserModel
from schemas import UserSchema
from db import db

blp = Blueprint("USERS", "users", description="Users operation")

@blp.route("/register")
class UserRegister(MethodView):
    @blp.arguments(UserSchema)
    def post(self, user_data):
        if UserModel.query.filter_by(username=user_data["username"]).first():
            abort(404, message="Username already exists")

        user = UserModel(
            username=user_data["username"],
            password=pbkdf2_sha256.hash(user_data["password"]),
        )
        db.session.add(user)
        db.session.commit()
        return {"message": "User created successfully"}, 201


@blp.route("/user/<int:id>")
class User(MethodView):
    @blp.response(201, UserSchema)
    def get(self, id):
        if UserModel.query.filter_by(id=id).first():
            user = UserModel.query.get_or_404(id)
            return user
        else:
            abort(404, message="User not found")

@blp.route("/login")
class UserLogin(MethodView):
    @blp.arguments(UserSchema)
    def post(self, user_data):
        user = UserModel.query.filter_by(username=user_data["username"]).first()
        if user and pbkdf2_sha256.verify(user_data["password"], user.password):
            access_token = create_access_token(identity=str(user.id))
            return {"Access Token": access_token}

        abort(404, message="Invalid Credentials")




