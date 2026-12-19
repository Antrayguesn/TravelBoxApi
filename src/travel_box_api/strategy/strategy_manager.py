import importlib
import inspect
import pkgutil
import time

import travel_box_api.strategy
from travel_box_api.data.base import Base
from travel_box_api.data.log import (
    ERROR_INVALID_STRATEGY,
    ERROR_MISSING_PARAMETER,
    INFO_END_PROCESS,
    INFO_LOADING_DATA,
    INFO_RUN_STRATEGIES,
    log,
)
from travel_box_api.error.no_parameters_found_error import NoParametersFoundError
from travel_box_api.strategy.strategy import Strategy
from travel_box_api.utils.singleton import Singleton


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
                        t1 = time.perf_counter()
                        return_strategy = strategy_running.run(**params)
                        t2 = time.perf_counter()
                        log(
                            INFO_END_PROCESS,
                            f"End of strategy {strat}",
                            "000",
                            strategy_name=strat,
                            spent_time_ms=(t2 - t1) * 1000,
                        )
                    except KeyError as e:
                        log(ERROR_MISSING_PARAMETER, f"Can found arg {e}", "000")
                        raise KeyError from e

            elif isinstance(strategy, str):
                strategy_running = self.strategies[strategy]
                t1 = time.perf_counter()
                return_strategy = strategy_running.run()
                t2 = time.perf_counter()
                log(
                    INFO_END_PROCESS,
                    f"End of strategy {strategy}",
                    "000",
                    strategy_name=strategy,
                    spent_time_ms=(t2 - t1) * 1000,
                )
            else:
                log(ERROR_INVALID_STRATEGY, f"Paramater not reconized {strategy}", self.SERVICE_CODE)
                raise NoParametersFoundError(f"Paramater not reconized {strategy}")

            if strategy_running:
                db_objects = strategy_running.get_db_objects()
                Base.save_all(db_objects)

        log(INFO_END_PROCESS, "End of process", "000")
        return return_strategy
