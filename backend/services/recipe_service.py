from flask import abort

from models.database import db
from models.recipe import Recipe


class RecipeService:
    FIELDS = {
        "name",
        "product_type",
        "max_defect_count",
        "max_single_defect_area",
        "max_total_defect_area",
        "outer_diameter_min",
        "outer_diameter_max",
        "inner_diameter_min",
        "inner_diameter_max",
        "pixel_per_mm",
        "sensitivity",
    }

    @staticmethod
    def list_recipes():
        return Recipe.query.order_by(Recipe.updated_at.desc()).all()

    @staticmethod
    def get_recipe(recipe_id):
        recipe = db.session.get(Recipe, recipe_id)
        if not recipe:
            abort(404, description="Recipe not found")
        return recipe

    @classmethod
    def create_recipe(cls, data):
        payload = cls._clean_payload(data)
        if not payload.get("name") or not payload.get("product_type"):
            abort(400, description="name and product_type are required")
        recipe = Recipe(**payload)
        db.session.add(recipe)
        db.session.commit()
        return recipe

    @classmethod
    def update_recipe(cls, recipe_id, data):
        recipe = cls.get_recipe(recipe_id)
        for key, value in cls._clean_payload(data).items():
            setattr(recipe, key, value)
        db.session.commit()
        return recipe

    @classmethod
    def delete_recipe(cls, recipe_id):
        recipe = cls.get_recipe(recipe_id)
        db.session.delete(recipe)
        db.session.commit()

    @classmethod
    def _clean_payload(cls, data):
        return {key: value for key, value in data.items() if key in cls.FIELDS}
