import importlib
import inspect
import pkgutil

import travel_box_api.strategy
from travel_box_api.data.log import INFO_END_PROCESS, INFO_LOADING_DATA, INFO_RUN_STRATEGIES, log
from travel_box_api.strategy.strategy import Strategy
from travel_box_api.utils.singleton import Singleton
from travel_box_api.data.base import Base


class StrategyManager(metaclass=Singleton):
    def __init__(self):
        self.SERVICE_CODE = "100"
        self.strategies = self.__load_strategies()

    def __load_strategies(self):
        strategies = {}
        for _, module_name, _ in pkgutil.walk_packages(
            travel_box_api.strategy.__path__, prefix=f"{travel_box_api.strategy.__name__}."
        ):
            if "_strategy" not in module_name:
                continue
            module = importlib.import_module(module_name)

            for _, obj in inspect.getmembers(module, inspect.isclass):
                if issubclass(obj, Strategy) and obj is not Strategy:
                    strategies[obj.__name__] = obj()

        return strategies

    def process(self):
        """
        Traite les données chargées.

        Raises:
            NotImplementedError: Cette méthode doit être implémentée par les sous-classes.
        """
        raise NotImplementedError("La méthode 'process' doit être implémentée par les sous-classes.")

    def run_sequence(self, sequence, **kwargs):
        log(INFO_RUN_STRATEGIES, f"Run strategies {sequence}", self.SERVICE_CODE)

        log(INFO_LOADING_DATA, "Loading data ...", "000")

        return_strategy = None
        strategy_running = None

        for strategy in sequence:
            if isinstance(strategy, dict):
                for strat, args in strategy.items():
                    strategy_running = self.strategies[strat]
                    try:
                        params = {arg: kwargs[arg] for arg in args}
                        return_strategy = strategy_running.run(**params)
                    except KeyError as e:
                        log("ERROR_0002", f"Can found arg {e}", "000")
                        raise KeyError from e

            elif isinstance(strategy, str):
                strategy_running = self.strategies[strategy]
                return_strategy = strategy_running.run()
            else:
                log("ERROR_0001", f"Paramater not reconized {strategy}", self.SERVICE_CODE)

            db_objects = strategy_running.get_db_objects()
            Base.save_all(db_objects)

        log(INFO_END_PROCESS, "End of process", "000")
        return return_strategy
