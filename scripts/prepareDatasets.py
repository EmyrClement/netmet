from analysis_tools import Dataset, Process
import sys
sys.path.append('/storage/ec6821/NetMET/HackathonOct25/netmet/L1NetMET/netMET/')

import utils.tools as tools

def get_data(dataset, output_y=True, output_df=False, nfiles=-1):
    # features to consider
    feature_params = {
        "inputs": ["Jet"],  # hwPt, hwEta, hwPhi
        "inputSums": ["methf", "mhthf", "ntt"],  # hwPt
        "nObj": 4,
        "useEmu": False,  # False if unpacked, True if emulated
    }

    branches = tools.getBranches(feature_params["inputs"], feature_params["useEmu"], False, False)
    if nfiles != -1:
        dataset_files = dataset.get_files(check_empty=True)[0:nfiles]
    else:
        dataset_files = dataset.get_files(check_empty=True)
    data = tools.getArrays(dataset_files, branches, len(dataset_files), None)

    if output_y:
        puppiMET, puppiMET_noMu = tools.getPUPPIMET(data)
        puppiMETNoMu_df = tools.arrayToDataframe(puppiMET_noMu, 'puppiMET_noMu', None)
        collections = tools.getCollections(data,  feature_params["inputSums"], feature_params["inputs"])
        df = tools.makeDataframe(collections, None, feature_params["nObj"], False)

        return df.copy(), puppiMETNoMu_df.copy()
    else:
        collections = tools.getCollections(data, feature_params["inputSums"], feature_params["inputs"])
        df = tools.makeDataframe(collections, None, feature_params["nObj"], False)
        return df.copy(), None

import pickle
import os
save_dir = "/storage/ec6821/NetMET/HackathonOct25/netmet/cached_data"
os.makedirs(save_dir, exist_ok=True)

def save_pickles(save_dir, X, Y, X_bkg, prefix="DATA"):
    base = os.path.join(save_dir, f"{prefix}/")
    os.makedirs(base, exist_ok=True)

    with open(base + "X.pkl", "wb") as f:
        pickle.dump(X, f)
    with open(base + "Y.pkl", "wb") as f:
        pickle.dump(Y, f)
    with open(base + "Xbkg.pkl", "wb") as f:
        pickle.dump(X_bkg, f)
    # optional metadata
    meta = {
        "prefix": prefix,
        "n_rows_X": len(X),
        "n_rows_Y": len(Y),
        "n_rows_X_bkg": len(X_bkg),
    }
    with open(base + "meta.json", "w") as f:
        import json
        json.dump(meta, f, indent=2)
    print("Saved:", base + "{X,Y,Xbkg,meta}")
print ("HERE")
p = Process("dummy", "Dummy process")

background_dataset = Dataset("background_nopum_new",
    # folder="/eos/user/b/bundocka/jec/zb24I_noJEC_noPUS_noPUM/",
    folder="/dice/users/ec6821/NetMet/Inputs/ZeroBias/zb25C-v1/",
    process=p,
    check_empty=False,
)
signal_dataset = Dataset("signal_nopum_new",
    # folder="/eos/user/b/bundocka/jec/zmu24I_noJEC_noPUS_noPUM/",
    folder="/dice/users/ec6821/NetMet/Inputs/Muon0/zmu_Run2025C_RAWRECO_5/",
    process=p,
    check_empty=False,
)
prefix = "2025C"

# background_dataset = Dataset("background_nopum_new",
#     folder="/dice/users/ec6821/NetMet/Inputs/ZeroBias/zb25F/",
#     process=p,
#     check_empty=False,
# )
# signal_dataset = Dataset("signal_nopum_new",
#     folder="/dice/users/ec6821/NetMet/Inputs/Muon0/zmu_Run2025F/",
#     process=p,
#     check_empty=False,
# )
# prefix = "2025F"

# background_dataset = Dataset("background_nopum_new",
#     folder="/dice/users/ec6821/NetMet/Inputs/ZeroBias/zb24I_noJEC_noPUS_noPUM/",
#     process=p,
#     check_empty=False,
# )
# signal_dataset = Dataset("signal_nopum_new",
#     folder="/dice/users/ec6821/NetMet/Inputs/Muon0/zmu24I_noJEC_noPUS_noPUM",
#     process=p,
#     check_empty=False,
# )
# prefix = "2024I"

print ("Preparing signal dataset...")
X, Y = get_data(dataset=signal_dataset, nfiles=1000)
print ("Preparing background dataset...")
X_bkg, _ = get_data(dataset=background_dataset, output_y=False, nfiles=200)
print ("Saving datasets...")
save_pickles(save_dir, X, Y, X_bkg, prefix=prefix)