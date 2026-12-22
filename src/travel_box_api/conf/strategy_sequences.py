# Request's data are passed by the data arg

SEQUENCES = {
    "HTTP:GET": {
        "/export_as_gpx": {"STRATEGIES": ["ExportClusterGPXStrategy"]},
        "/clusters/": {"STRATEGIES": ["GetClustersStrategy"]},
        "/tags/": {"STRATEGIES": ["GetTagsStrategy"]},
        "/cluster/<uuid:cluster_id>": {"STRATEGIES": [{"GetClusterStrategy": ["cluster_id"]}]},
        "/image/<uuid:image_id>/tags": {"STRATEGIES": [{"GetImageTagsStrategy": ["image_id"]}]},
        "/map_cluster": {"STRATEGIES": ["GetClusterMapStrategy"]},
        "/batch/import_from_dir": {
            "STRATEGIES": [
                "ImportClustersFromStructuredDirsStrategy",
            ]
        },
        "/batch/import_images": {"STRATEGIES": ["ImportImageStrategy", "GroupAllPhotosByLocationStrategy"]},
        "/batch/find_place": {"STRATEGIES": ["FindPlaceNameStrategy"]},
        "/batch/purge_cluster": {"STRATEGIES": ["ClearEmptyClusterStrategy"]},
        "/batch/cluster_geocoding": {"STRATEGIES": ["ClusterGeocodingStrategy"]},
        "/batch/import_all": {
            "STRATEGIES": [
                "ImportImageStrategy",
                "GroupAllPhotosByLocationStrategy",
                "ImportClustersFromStructuredDirsStrategy",
            ]
        },
    },
    "HTTP:POST": {
        "/image/<uuid:image_id>/tag/<string:tag_label>": {
            "STRATEGIES": [{"AddImageTagStrategy": ["image_id", "tag_label"]}]
        }
    },
    "HTTP:DELETE": {
        "/image/<uuid:image_id>/tag/<uuid:tag_id>": {"STRATEGIES": [{"DeleteImageTagStrategy": ["image_id", "tag_id"]}]}
    },
}
