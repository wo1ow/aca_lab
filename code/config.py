from dataclasses import dataclass

@dataclass
class Config:
    # RS counts
    n_load_rs: int = 2
    n_add_rs: int = 3
    n_mul_rs: int = 2
    n_div_rs: int = 1

    # FU counts
    n_load_fu: int = 1
    n_add_fu: int = 1
    n_mul_fu: int = 1
    n_div_fu: int = 1

    # latencies (cycles)
    lat_load: int = 2
    lat_add: int = 4
    lat_mul: int = 7
    lat_div: int = 20

    # CDB width (classic = 1)
    cdb_width: int = 1

