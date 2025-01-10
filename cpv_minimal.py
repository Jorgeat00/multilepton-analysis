from CMGRDF import *
import pathlib
datadir = str(pathlib.Path(__file__).resolve().parent / "data")

from data.trigger import trigger_definition_sequence
from utils.leptonScaleFactors  import leptonSFsequences
from utils.btagSF              import btagsf_sequences
from utils.jmesequences        import jme_sequences, jme_sequences_after
from data.datasets import data_3l as all_data, run2eras, run3eras, eras, P

from CMGRDF.stat import DatacardWriter

from data.common_selections import lepton_selection, jet_selection_forward

lumi = {
    '2016APV': 19.5,
    '2016': 16.8,
    '2017': 41.5,
    '2018': 59.7,
    '2022': 8.0,
    "2022EE" : 26.7,
}


runSnapshot=False
runPlots=False
testSignal=False
runCards=True

Declare("".join(open( "functions.cc")))
Declare("".join(open("cpv/training_class_v2.cc")))


networks=[
    #{ "name" : "jul24_ctWI_all_nb_4000_lr_1e-5v0_fromOnlytZq_15", "variable" : "ctWI_score", "binning" : [-0.5, -0.033686660194490195, -0.01342677587230441, -0.00497758642684759, 0.0, 0.00497758642684759, 0.01342677587230441, 0.033686660194490195, 0.5]},
    #{ "name" : "jul27_ctZI_full_nb_2000_lr_1e-4v0_82"           , "variable" : "ctZI_score", "binning" : [-0.5,-0.016952030910084223,-0.008543006945103302,-0.004190876956209888,0.0,0.004190876956209888,0.008543006945103302,0.016952030910084223,0.5]},
    #{ "name" : "sep18_peryear_ctWI_all_nb_2000_lr_5e-5v0_fromOnlytZq_61", "variable" : "ctWI_score", "binning" : [-1.0, -0.05983845311931819, -0.030445079208954635, -0.016159606453781873, -0.006969454498412362, 0.0, 0.006969454498412362, 0.016159606453781873, 0.030445079208954635, 0.05983845311931819, 1.0]},
    #{ "name" : "sep18_peryear_ctZI_full_nb_2000_lr_5e-5_fromOnlyttZ_62", "variable" : "ctZI_score", "binning"  : [-1.0, -0.026469554222303657, -0.01737048557218894, -0.011729604555036485, -0.007195317978156273, 0.0, 0.007195317978156273, 0.011729604555036485, 0.01737048557218894, 0.026469554222303657, 1.0]},
    { "name" : "sep18_peryear_ctWI_all_nb_2000_lr_5e-5v0_fromRun2_37", "variable" : "ctWI_score", "binning" : [-1.0, -0.05731020599023443, -0.029543903845664653, -0.015674668782080695, -0.0066436611051414, 0.0, 0.0066436611051414, 0.015674668782080695, 0.029543903845664653, 0.05731020599023443, 1.0]},
    { "name" : "sep18_peryear_ctZI_full_nb_2000_lr_1e-4_fromRun2_32", "variable" : "ctZI_score", "binning"  : [-1.0, -0.02601987689311082, -0.017020959757288134, -0.011533643141187653, -0.00709526495176328, 0.0, 0.00709526495176328, 0.011533643141187653, 0.017020959757288134, 0.02601987689311082, 1.0]},
]

for network in networks:
    Declare(f'OnnxDNNEvaluator {network["variable"]}_eval("{datadir}/networks/{network["name"]}.onnx", true);')
                         
inputVars=[x for x in dir(ROOT.cpvTraining) if x.startswith("_input")]

print("add met filters") 
cuts=[         AddWeight("prescaleFromSkim", "prescaleFromSkim", onData=True, onDataDriven=True),
               Cut("filters", "Flag_goodVertices && Flag_globalSuperTightHalo2016Filter && Flag_HBHENoiseFilter && Flag_HBHENoiseIsoFilter && Flag_EcalDeadCellTriggerPrimitiveFilter && Flag_BadPFMuonDzFilter && Flag_BadPFMuonFilter && Flag_ecalBadCalibFilter"),
               Cut("filters_data", "Flag_eeBadScFilter", onMC=False),
               trigger_definition_sequence, 
               Cut("trigger", "Trigger_2lss"),
               lepton_selection,
               Cut("trilep", "nLepFO>=3"),
               Cut("cleanup", "minMllFO > 20"),
               Cut("pt251515", "(LepFO_conePt[0] > 25) && (LepFO_conePt[1] > 15) && (LepFO_conePt[2] > 15)"),
               Cut("TTT", "(LepFO_isTight[0]) && (LepFO_isTight[1]) && (LepFO_isTight[2])"),
               Define( "Z_candidate_pair", "bestPairByMass( allPairs(nLepFO), LepFO_p4, 91.2)"), # gets the indices of the pair closest to 91.2
               Define( "mZ1_FO", "(LepFO_p4[Z_candidate_pair.first]+LepFO_p4[Z_candidate_pair.second]).M()"),
               Define( "nMuons", "(abs(LepFO_pdgId[0]) == 13) +(abs(LepFO_pdgId[1]) == 13) +(abs(LepFO_pdgId[2]) == 13) "),
               jme_sequences,
               jet_selection_forward,
               jme_sequences_after,
               Cut( "zpeak", "TMath::Abs( mZ1_FO - 91.16) < 15"),
               Cut( "1bl", "nBJetMedium25>0"),
               leptonSFsequences,
               btagsf_sequences,
               AddWeight("mcWeight", "puWeight*leptonSF_weight_3l*leptonSFreco_weight_3l*btagSF_fixedWP*weight_jetPUId", onData=False, onDataDriven=False), #
               Cut( "1j", "nJet25 > 1"), 
               [Define("eraFlag", "%d"%i, eras=[era]) for i,era in enumerate("2016,2016APV,2017,2018,2022,2022EE".split(","))],
               Define( "trainingInputs", "prepareTraining( LepFO_p4, LepFO_pdgId, SelJet_p4, (SelJet_btagDeepFlavB > bTagCut_medium) & (SelJet_isCentral), (SelJet_btagDeepFlavB > bTagCut_loose) & (SelJet_isCentral), Z_candidate_pair, MET_pt, MET_phi)"),
               [Define(x, f"trainingInputs.{x}") for x in inputVars],
               Define( "cpvWeights", "get_cpv_weights( LHEReweightingWeight )", onData=False, onDataDriven=False),
               [Define(x,  f"cpvWeights.{x}", onData=False, onDataDriven=False) for x in ["_input_weight_sm", "_input_weight_lin_ctZI", "_input_weight_lin_ctWI"]],
               [Define(network['variable'], f"{network['variable']}_eval.run({{_input_lw_px,_input_lw_py,_input_lw_pz,_input_lw_q,_input_met_px,_input_met_py,_input_zplus_px,_input_zplus_py,_input_zplus_pz,_input_zminus_px,_input_zminus_py,_input_zminus_pz,_input_j1_px,_input_j1_py,_input_j1_pz,_input_j1_btag,_input_j2_px,_input_j2_py,_input_j2_pz,_input_j2_btag,_input_j3_px,_input_j3_py,_input_j3_pz,_input_j3_btag,_input_j4_px,_input_j4_py,_input_j4_pz,_input_j4_btag,_input_j5_px,_input_j5_py,_input_j5_pz,_input_j5_btag,float(eraFlag)}})") for network in networks],

]



cuts_3l_ctZI_region = Flow("SR_3l_ctZI", cuts + [Cut("ctZI_vs_ctWI", "TMath::Abs(ctZI_score[0]) >= TMath::Abs( ctWI_score[0] )")])
cuts_3l_ctWI_region = Flow("SR_3l_ctWI", cuts + [Cut("ctZI_vs_ctWI", "TMath::Abs(ctZI_score[0]) < TMath::Abs( ctWI_score[0] )")])


crossed_terms=[ ('ctWI_1p0_ctZI_1p0', 46)]

splits = {} # ("TTLL_CPV","2018"):18 }
for signal in ["TTLL_CPV", "TZQ_CPV"]:
    inputmap : dict[str, Source] = dict() 
    for era in eras:
        postFix = '_forEval' if era in run2eras else ''
        if (signal,era) in splits:
            inputmap[era] = Source(f"{signal}{postFix}", [ P.format(name=f"{signal}{postFix}.split{i}", era=era) for i in range(splits[(signal,era)])])
        else:
            inputmap[era] = Source(f"{signal}{postFix}", P.format(name=f"{signal}{postFix}", era=era), era=era)
    for point, index in [('sm', 81), ("ctZI_1p0", 11), ("ctZI_m1p0", 12), ("ctWI_1p0", 7), ("ctWI_m1p0", 8)] + crossed_terms: # , ("ctGI_1p0", 15), ("ctGI_m1p0", 16)  ]: 
        all_data.append( Process( f"{signal}_{point}",
                                  [
                                      MCSample(signal+'_forEval', inputmap, xsec="4*xsec", eras=run2eras,hooks=[Append(AddWeight("point", f"LHEReweightingWeight[{index}]"))], genSumWeightName="LHEReweightingSumw[81]*genEventSumw"),
                                      MCSample(signal, inputmap, xsec="xsec", eras=run3eras, hooks=[Append(AddWeight("point", f"LHEReweightingWeight[{index}]"))], genSumWeightName="LHEReweightingSumw[81]*genEventSumw"),
                                  ], signal=True, fillColor=ROOT.kBlue))

if __name__ == "__main__":
    from CMGRDF.cmdline import processorFromCommandLineArgs
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("-s", "--seq", help="Run sequentially", action="store_true")
    parser.add_argument("-e", "--era", help="Era to run on", default="2018", choices=eras+["all"])
    maker, args = processorFromCommandLineArgs(parser)
    erasToRun =eras if args.era == "all" else [args.era]
    plotdir = "plots_nov20"
    if args.era != "all": 
        plotdir += f"_{args.era}"
    if args.withSystematics:
        plotdir += "_syst"

    plots=[Plot(networks[0]['variable'], networks[0]['variable'] , networks[0]['binning'], logy=True, yMin=0.1, legend="off") ]
    maker.book(all_data  , lumi, cuts_3l_ctWI_region  , plots, eras=erasToRun)

    plots=[Plot(networks[1]['variable'], networks[1]['variable'] , networks[1]['binning'], logy=True, yMin=0.1, legend="off") ]
    maker.book(all_data  , lumi, cuts_3l_ctZI_region  , plots, eras=erasToRun)
    if args.seq: maker.runSourcesSequentially()
    results=maker.runPlots(mergeEras=True)
    PlotSetPrinter(topRightText="L = %(lumi).1f fb^{-1} (13 TeV)", showErrors=True, noStackSignals=True).printSet(results, f"{plotdir}/{{flow}}",  maxRatioRange=(0.5,1.5), showRatio=True)

    cardMaker = DatacardWriter(regularize=True, autoMCStats=True)
    cardMaker.makeCards(results, MultiKey(name=networks[0]['variable']), f"{plotdir}/{{flow}}")
    cardMaker.makeCards(results, MultiKey(name=networks[1]['variable']), f"{plotdir}/{{flow}}")



    
    
