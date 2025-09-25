import ase.io
from ase.build import bulk
from pymatgen.io.ase import AseAtomsAdaptor
from autoplex.misc.castep.jobs import BaseCastepMaker, CastepStaticMaker
from autoplex.misc.castep.utils import CastepInputGenerator, CastepStaticSetGenerator
from autoplex.data.common.flows import DFTStaticLabelling
from autoplex.data.common.jobs import collect_dft_data
from jobflow import Flow
from jobflow_remote import submit_flow

atoms = ase.io.read('train.extxyz', ':')
structures = [AseAtomsAdaptor.get_structure(at) for at in atoms]

castep_maker = CastepStaticMaker(
        name="test_castep",
        input_set_generator=CastepStaticSetGenerator(
            user_param_settings={
            'cut_off_energy': 300.0,
            'xc_functional': 'PBE',
            'max_scf_cycles': 100,
            },
            user_cell_settings={
            'kpoint_mp_spacing': 0.07
            }
        ),
    )

job_dft = DFTStaticLabelling(
    isolated_atom=True,
    isolated_species=None,
    isolatedatom_box=[20, 20, 20],
    dimer=False,
    dimer_species=None,
    dimer_box=[20, 20, 20],
    dimer_range=[1.0, 5.0],
    dimer_num=10,
    static_energy_maker=castep_maker,
    static_energy_maker_isolated_atoms=None,
).make(structures=structures,
       config_type='bulk')

job_collect_data = collect_dft_data(dft_dirs=job_dft.output, dft_ref_file='dft_ref.extxyz')

benchmark_flow = Flow([job_dft, job_collect_data], output=job_collect_data.output)

resources = {"nodes": 1, "ntasks_per_node": 16, "partition": "devel", "time": "00:10:00"}
# resources = {"qverbatim": "#SBATCH --reservation=castep_workshop", 
#              "nodes": 1, 
#              "ntasks_per_node": 16, 
#              "partition": "short", 
#              "time": "05:00:00"}

print(submit_flow(benchmark_flow, worker="autoplex_arc_worker", resources=resources, project="autoplex_arc"))
