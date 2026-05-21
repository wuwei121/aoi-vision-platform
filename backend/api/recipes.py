from flask import Blueprint, jsonify, request

from services.recipe_service import RecipeService

recipes_bp = Blueprint("recipes", __name__, url_prefix="/api/recipes")


@recipes_bp.get("")
def list_recipes():
    recipes = RecipeService.list_recipes()
    return jsonify({"items": [recipe.to_dict() for recipe in recipes]})


@recipes_bp.post("")
def create_recipe():
    recipe = RecipeService.create_recipe(request.get_json(silent=True) or {})
    return jsonify(recipe.to_dict()), 201


@recipes_bp.put("/<int:recipe_id>")
def update_recipe(recipe_id):
    recipe = RecipeService.update_recipe(recipe_id, request.get_json(silent=True) or {})
    return jsonify(recipe.to_dict())


@recipes_bp.delete("/<int:recipe_id>")
def delete_recipe(recipe_id):
    RecipeService.delete_recipe(recipe_id)
    return jsonify({"message": "deleted"})
