import os

import numpy as np
from flask import Flask, jsonify, request, send_from_directory

from travel_box_api.conf.strategy_sequences import SEQUENCES
from travel_box_api.strategy.strategy_manager import StrategyManager

from travel_box_api.data.base import Base
from travel_box_api.data.database import engine

DEFAULT_IMPORT_DIR_PATH = "sorted/"
IMPORTED_DIR_PATH_VAR = "TB_IMPORTED_DIR_PATH"

DEFAULT_PHOTOS_DIR_PATH = "photos/"
UNSORTED_PHOTOS_PATH_VAR = "TB_UNSORTED_PHOTOS_PATH"

UNSORTED_PHOTOS_PATH = os.environ.get(UNSORTED_PHOTOS_PATH_VAR, DEFAULT_PHOTOS_DIR_PATH)
SORTED_PHOTOS_PATH = os.environ.get(IMPORTED_DIR_PATH_VAR, DEFAULT_IMPORT_DIR_PATH)

app = Flask(__name__)

strategy_manager = StrategyManager()


with engine.connect() as conn:
    # Create database schema
    Base.metadata.create_all(engine)
    print("CREATED")


# Dynamic
for method, routes in SEQUENCES.items():
    for route, config in routes.items():
        strategies = config.get("STRATEGIES", [])

        def endpoint_function(strategies=strategies):
            def handler(**kwargs):
                args = np.array([list(s.values()) for s in strategies if isinstance(s, dict)]).flatten().tolist()
                if "data" in args:
                    response = strategy_manager.run_sequence(strategies, data=request.json, **kwargs)
                else:
                    response = strategy_manager.run_sequence(strategies, **kwargs)
                return jsonify(response)

            return handler

        endpoint_name = f"{method}_{route.replace('/', '_')}".strip("_")
        app.route(route, methods=[method], endpoint=endpoint_name)(endpoint_function())


@app.route("/photos/<path:filename>")
def serve_photos(filename):
    filename = filename.replace(UNSORTED_PHOTOS_PATH[1:], "")
    return send_from_directory(UNSORTED_PHOTOS_PATH, filename[1:])


@app.route("/photos/sorted/<path:filename>")
def serve_sorted(filename):
    return send_from_directory("../../sorted", filename)


if __name__ == "__main__":
    app.run()
