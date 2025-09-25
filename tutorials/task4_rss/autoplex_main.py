from autoplex.settings import RssConfig
from autoplex.auto.rss.flows import RssMaker
from autoplex.misc.castep.jobs import CastepStaticMaker
from autoplex.misc.castep.utils import CastepStaticSetGenerator
from jobflow import Flow
from jobflow_remote import submit_flow


rss_config = RssConfig.from_file('/u/vld/iclb0745/workflow/tutorials/task4_rss/rss_config.yaml')

castep_maker = CastepStaticMaker(
    name="static_castep",
    input_set_generator=CastepStaticSetGenerator(
        user_param_settings={
            "cut_off_energy": 350.0, 
            "xc_functional": "PBE",
            "max_scf_cycles": 1000,
            "elec_energy_tol": 1e-5,
            "smearing_scheme": "Gaussian",
            "smearing_width": 0.05,   
            "spin_polarized": False,
            "finite_basis_corr": "none",
            "perc_extra_bands": 50  
        },
        user_cell_settings={
            "kpoint_mp_spacing": 0.05, 
        },
    ),
)

rss_job = RssMaker(name="Si_castep", 
                   rss_config=rss_config,
                   static_energy_maker=castep_maker,
                   static_energy_maker_isolated_atoms=castep_maker,
                   ).make()

resources = {"nodes": 1, "ntasks_per_node": 16, "partition": "devel", "time": "00:10:00"}
# resources = {"qverbatim": "#SBATCH --reservation=castep_workshop", 
#              "nodes": 1, 
#              "ntasks_per_node": 16, 
#              "partition": "short", 
#              "time": "05:00:00"}

print(submit_flow(rss_job , worker="autoplex_arc_worker", resources=resources, project="autoplex_arc"))

# try `jf job output db_id/uuid` in terminal