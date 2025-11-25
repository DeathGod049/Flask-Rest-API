from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError
from flask_jwt_extended import jwt_required
from db import db
from models import TagModel, StoreModel, ItemModel
from schemas import TagsSchema, PlainTagsSchema, TagAndItemSchema

blp = Blueprint("Tags", "tags", description="Tag related operations")

@blp.route("/store/<string:store_id>/tag")
class TagInStore(MethodView):
    @jwt_required()
    @blp.response(200, TagsSchema(many=True))
    def get(self, store_id):
        store = StoreModel.query.get_or_404(store_id)
        return store.tags.all()

    @jwt_required()
    @blp.arguments(PlainTagsSchema)
    @blp.response(201, TagsSchema)
    def post(self, tag_data, store_id):
        if TagModel.query.filter(TagModel.store_id == store_id, TagModel.name == tag_data['name']).first():
            abort(400, message="Tag already exists")

        tag = TagModel(**tag_data, store_id=store_id)
        try:
            db.session.add(tag)
            db.session.commit()

        except SQLAlchemyError as e:
            db.session.rollback()
            abort(
                    500,
                    message=str(e)
            )
        return tag


@blp.route("/store/tags")
class Tag(MethodView):
    @jwt_required()
    @blp.response(200, TagsSchema(many=True))
    def get(self):
        return TagModel.query.all()

@blp.route("/store/<string:item_id>/tag/<string:tag_id>")
class LinkTagToItem(MethodView):
    @jwt_required()
    @blp.response(201, TagsSchema)
    def post(self, item_id, tag_id):
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)
        item.tags.append(tag)

        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError as e:
            db.session.rollback()
            abort(400, message="An error occurred while inserting the tag")

        return tag

    @jwt_required()
    @blp.response(200, TagAndItemSchema)
    def delete(self, item_id, tag_id):
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)

        item.tags.remove(tag)
        try:
            db.session.delete(item)
            db.session.commit()
        except SQLAlchemyError as e:
            db.session.rollback()
            abort(400, message="An error occurred while deleting tag")
        return tag
