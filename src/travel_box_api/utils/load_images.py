import os

from pilgrim_orchestrator.service.log import get_logger, log_event

from travel_box_api.data.image_data import ImageData
from travel_box_api.data.log import (
    DEBUG_PHOTO_CURRENTLY_PROCESS,
    EXCEPTION_IMAGE_LOADING,
    INFO_LOADING_PHOTO,
    WARNING_UNEXECPT_ERROR,
)

logger = get_logger(__package__.split(".")[0])


def load_images_from_dir(path, exclude_list: list = None):
    """Load images and extract their EXIF data using ImageData class"""
    if exclude_list is None:
        exclude_list = []
    log_event(logger, INFO_LOADING_PHOTO, f"Loading photo data from path : {path}", path=path)
    data_images = {}
    for root, _, files in os.walk(path):
        for file_photo in files:
            file_path = os.path.join(root, file_photo)
            log_event(logger, DEBUG_PHOTO_CURRENTLY_PROCESS, f"Trying to load {file_path}", photo_path=file_path)
            if not file_photo.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            try:
                image_data = ImageData(file_path)
                log_event(logger, DEBUG_PHOTO_CURRENTLY_PROCESS, f"Photo loaded {image_data.sha256}", hash=image_data.sha256)
                if exclude_list and image_data.sha256 in exclude_list:
                    continue
            except Exception as e:
                # We dont want stop the process for a unexcept error
                # Just log and trace
                log_event(logger, WARNING_UNEXECPT_ERROR, f"UNEXECPT ERROR : {e}", file_path=file_path)
                continue

            data_images[file_path] = image_data
    return data_images


def image_data_factory(path, exclude_list: list = None):
    """Load images and extract their EXIF data using ImageData class"""
    if exclude_list is None:
        exclude_list = []
    log_event(logger, INFO_LOADING_PHOTO, f"Loading photo data from path : {path}", path=path)
    exclude_set = set(exclude_list or ())
    for root, _, files in os.walk(path):
        for file_photo in files:
            file_path = os.path.join(root, file_photo)
            log_event(logger, DEBUG_PHOTO_CURRENTLY_PROCESS, f"Trying to load {file_path}", photo_path=file_path)

            if not file_photo.lower().endswith((".jpg", ".jpeg", ".png")):
                continue

            try:
                image_data = ImageData(file_path)

                if exclude_set and image_data.sha256 in exclude_set:
                    continue

                log_event(logger, DEBUG_PHOTO_CURRENTLY_PROCESS, f"Photo loaded {image_data.sha256}", hash=image_data.sha256)

                yield image_data

            except Exception as e:
                # We dont want stop the process for a unexcept error
                # Just log and trace
                log_event(logger, WARNING_UNEXECPT_ERROR, f"UNEXECPT ERROR : {e}", file_path=file_path)
                continue


def load_images_from_paths_list(paths_list: list):
    for path in paths_list:
        try:
            yield ImageData(path)
        except Exception as e:
            log_event(logger, EXCEPTION_IMAGE_LOADING, str(e))
            continue
