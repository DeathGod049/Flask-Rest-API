from flask.views import MethodView
from flask_smorest import Blueprint, abort
from werkzeug.exceptions import InternalServerError
from flask_jwt_extended import jwt_required
from models import StoreModel
from schemas import StoreSchema
from db import db


blp = Blueprint("Stores", "stores", description="Operations on stores")


@blp.route("/store/<string:store_id>")
class Store(MethodView):
    @jwt_required()
    @blp.response(200, StoreSchema)
    def get(cls, store_id):
        store = StoreModel.query.get_or_404(store_id)
        return store

    @jwt_required()
    def delete(cls, store_id):
        store = StoreModel.query.get_or_404(store_id)
        db.session.delete(store)
        db.session.commit()
        return {"success": "Store has been deleted"}


@blp.route("/store")
class StoreList(MethodView):
    @jwt_required()
    @blp.response(200, StoreSchema(many=True))
    def get(cls):
        return StoreModel.query.all()

    @jwt_required()
    @blp.arguments(StoreSchema)
    @blp.response(201, StoreSchema)
    def post(cls, store_data):
        store = StoreModel(**store_data)
        print(store)

        try:
            db.session.add(store)
            db.session.commit()
            return store
        except InternalServerError as e:
            return {"message": str(e)}
        except:
            abort(400, message="An error occurred! Please try again with correct data payload")
