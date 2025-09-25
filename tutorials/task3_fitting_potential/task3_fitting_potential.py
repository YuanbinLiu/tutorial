from autoplex.fitting.common.flows import MLIPFitMaker
from jobflow import Flow
from jobflow_remote import submit_flow

macefit = MLIPFitMaker(
    mlip_type="MACE",
    num_processes_fit=16,
    apply_data_preprocessing=False,
).make(
    database_dir='/data/chem-amais/iclb0745/work/rss_training_dataset',
    isolated_atom_energies={14: -0.84696938},
    model="MACE",
    config_type_weights='{"Default":1.0}',
    hidden_irreps="32x0e + 32x1o",
    r_max=3.0,
    batch_size=5,
    max_num_epochs=10,
    start_swa=5,
    ema_decay=0.99,
    correlation=3,
    loss="huber",
    default_dtype="float32",
    device="cpu",
)

fit_flow = Flow(macefit, output=macefit.output)

resources = {"nodes": 1, "ntasks_per_node": 16, "partition": "devel", "time": "00:10:00"}
# resources = {"qverbatim": "#SBATCH --reservation=castep_workshop", 
#              "nodes": 1, 
#              "ntasks_per_node": 16, 
#              "partition": "short", 
#              "time": "00:20:00"}

print(submit_flow(fit_flow , worker="autoplex_arc_worker", resources=resources, project="autoplex_arc"))

# try `jf job output db_id/uuid` in terminal