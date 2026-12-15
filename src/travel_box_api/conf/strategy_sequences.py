# Request's data are passed by the data arg

SEQUENCES = {
    "GET": {
        "/export_as_gpx": {"STRATEGIES": ["ExportClusterGPXStrategy"]},
        "/clusters/": {"STRATEGIES": ["GetClustersStrategy"]},
        "/cluster/<uuid:cluster_id>": {"STRATEGIES": [{"GetClusterStrategy": ["cluster_id"]}]},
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
        "/batch/import_all": {"STRATEGIES": [
            "ImportImageStrategy",
            "GroupAllPhotosByLocationStrategy",
            "ImportClustersFromStructuredDirsStrategy"
        ]}
    }
}
