from travel_box_api.data.log import INFO_END_PROCESS, INFO_PROCESSING_DATA, INFO_RUN_STRATEGY, log
from travel_box_api.data.base import Base


class Strategy:
    """
    Classe mère représentant une stratégie de traitement par lots.
    """

    def __init__(self):
        """
        Initialise un objet Stragegy avec les répertoires d'entrée et de sortie.
        """
        self.STRATEGY_CODE = "00"
        self.db_objects_to_save = []

    def log(self, code, msg, **kwargs):
        log(code=code, msg=msg, service_code=self.STRATEGY_CODE, **kwargs)

    def process(self):
        """
        Traite les données chargées.

        Raises:
            NotImplementedError: Cette méthode doit être implémentée par les sous-classes.
        """
        raise NotImplementedError("La méthode 'process' doit être implémentée par les sous-classes.")

    def run(self, **kwargs):
        """
        Exécute la stratégie complète de traitement par lots.
        """
        self.log(INFO_RUN_STRATEGY, f"Run strategy {self.__class__.__name__}")

        self.log(INFO_PROCESSING_DATA, "Processing data ...")
        return_value = self.process(**kwargs)

        self.log(INFO_END_PROCESS, "End of strategy")
        return return_value

    def add_db_object(self, obj: Base):
        self.db_objects_to_save.append(obj)

    def get_db_objects(self):
        return self.db_objects_to_save

    def clear_db_objects(self):
        self.db_objects_to_save.clear()
