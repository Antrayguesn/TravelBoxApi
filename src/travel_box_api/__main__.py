import os
import logging

from flask import Flask, send_from_directory
from pilgrim_orchestrator.pilgrim_orchestrator import PilgrimOrchestrator
from pilgrim_orchestrator.service.log import JsonFormatter

from travel_box_api.data.base import Base
from travel_box_api.data.database import engine

DEFAULT_IMPORT_DIR_PATH = "sorted/"
IMPORTED_DIR_PATH_VAR = "TB_IMPORTED_DIR_PATH"

DEFAULT_PHOTOS_DIR_PATH = "photos/"
UNSORTED_PHOTOS_PATH_VAR = "TB_UNSORTED_PHOTOS_PATH"

UNSORTED_PHOTOS_PATH = os.environ.get(UNSORTED_PHOTOS_PATH_VAR, DEFAULT_PHOTOS_DIR_PATH)
SORTED_PHOTOS_PATH = os.environ.get(IMPORTED_DIR_PATH_VAR, DEFAULT_IMPORT_DIR_PATH)

app = Flask(__name__)


logger = logging.getLogger()
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)


po = PilgrimOrchestrator(__package__, Base.save_all, listener_context={"flask_app": app})

with engine.connect() as conn:
    # Create database schema
    Base.metadata.create_all(engine)

po.run()


@app.route("/photos/<path:filename>")
def serve_photos(filename):
    filename = filename.replace(UNSORTED_PHOTOS_PATH[1:], "")
    return send_from_directory(UNSORTED_PHOTOS_PATH, filename[1:])


@app.route("/photos/sorted/<path:filename>")
def serve_sorted(filename):
    return send_from_directory("../../sorted", filename)


if __name__ == "__main__":
    app.run()
