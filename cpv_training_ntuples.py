# remove 2018 prefiring

import CMGRDF

from CMGRDF import *
from CMGRDF.collectionUtils import DefineMinMass, DefineSkimmedCollection, DefineP4

from CMGRDF.modifiers import Prepend 
from data.trigger import trigger_definition_sequence
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from utils.leptonScaleFactors  import leptonSFsequences
from utils.btagSF              import btagsf_sequences
from utils.jmesequences        import jme_sequences
from data.datasets import data_3l as all_data
import ROOT
ROOT.EnableImplicitMT(16)
import numpy as np 
from data.common_selections import lepton_selection, tau_selection, jet_selection_notau, jet_selection_forward
eras  =  ["2018", "2016APV", "2016", "2017"] 

lumi = {
    '2016APV': 19.5,
    '2016': 16.8,
    '2017': 41.5,
    '2018': 59.7,
}


P="root://eoscms.cern.ch//eos/cms/store/cmst3/group/tthlep/sesanche/NanoTrees_forCMGRDF_100524_summerstudent/{era}/{name}.root"



runSnapshot=False
runPlots=True
testSignal=False

ROOT.gInterpreter.Declare(open( "functions.cc").read())
ROOT.gInterpreter.Declare(open( "cpv/training_class_v2.cc").read())


networks= [
    #"jul22_ctZI_ttz_nb_4000_lr_1e-5v0_from_onlyttz__0",
    #"jul22_ctZI_ttz_nb_4000_lr_1e-5v0_from_nomcweight_10",
    #"jul22_ctZI_ttz_nb_4000_lr_1e-5v0_from_onlyttz_5"
    #"jul22_ctWI_all_nb_4000_lr_1e-5v0_fromOnlytZq_5"
    "jul24_ctWI_all_nb_4000_lr_1e-5v0_fromOnlytZq_5",
    "jul24_ctWI_all_nb_4000_lr_1e-5v0_fromOnlytZq_10",
    "jul24_ctWI_all_nb_4000_lr_1e-5v0_fromOnlytZq_15",
]

for network in networks:
    ROOT.gInterpreter.Declare(f'OnnxDNNEvaluator {network.replace("-","m")}_eval("data/networks/{network}.onnx", true);')
                         
inputVars=[x for x in dir(ROOT.cpvTraining) if x.startswith("_input")]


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
               #jme_sequences,
               jet_selection_forward,
               Cut( "zpeak", "TMath::Abs( mZ1_FO - 91.16) < 15"),
               Cut( "1bl", "nBJetMedium25>0"),
               leptonSFsequences,
               btagsf_sequences,
               AddWeight("mcWeight", "puWeight*leptonSF_weight_2l*leptonSFreco_weight_2l*btagSF_fixedWP", onData=False, onDataDriven=False), #
               Cut( "1j", "nJet25 > 1"), 
               [Define("eraFlag", "%d"%i, eras=[era]) for i,era in enumerate("2016,2016APV,2017,2018,2022,2022EE")],
               Define( "trainingInputs", "prepareTraining( LepFO_p4, LepFO_pdgId, SelJet_p4, (SelJet_btagDeepFlavB > bTagCut_medium) & (SelJet_isCentral), (SelJet_btagDeepFlavB > bTagCut_loose) & (SelJet_isCentral), Z_candidate_pair, MET_pt, MET_phi)"),
               [Define(x, f"trainingInputs.{x}") for x in inputVars],
               Define( "cpvWeights", "get_cpv_weights( LHEReweightingWeight )", onData=False, onDataDriven=False),
               [Define(x,  f"cpvWeights.{x}", onData=False, onDataDriven=False) for x in ["_input_weight_sm", "_input_weight_lin_ctZI", "_input_weight_lin_ctWI"]],
               [Define(network.replace('-','m'), f"{network.replace('-','m')}_eval.run({{_input_lw_px,_input_lw_py,_input_lw_pz,_input_lw_q,_input_met_px,_input_met_py,_input_zplus_px,_input_zplus_py,_input_zplus_pz,_input_zminus_px,_input_zminus_py,_input_zminus_pz,_input_j1_px,_input_j1_py,_input_j1_pz,_input_j1_btag,_input_j2_px,_input_j2_py,_input_j2_pz,_input_j2_btag,_input_j3_px,_input_j3_py,_input_j3_pz,_input_j3_btag,_input_j4_px,_input_j4_py,_input_j4_pz,_input_j4_btag,_input_j5_px,_input_j5_py,_input_j5_pz,_input_j5_btag}})") for network in networks],

]



cuts_3l = Flow("SR_3l", cuts)


maker = Processor()


skimpath="/data/sesanche/cpv_training_tuples_v5/{suffix}/{name}_{era}.root"
hook_even= Append( [Cut("even",  "event % 2 == 0"), AddWeight("sm_weight", "_input_weight_sm"), AddWeight("resampling_weight", "2.0")]) # multiply by 2 to get the right normalization
hook_odd = Append( [Cut("even",  "event % 2 != 0"), AddWeight("sm_weight", "_input_weight_sm"), AddWeight("resampling_weight", "2.0")]) # multiply by 2 to get the right normalization
hook_fifth     = Prepend( [Cut("even",  "event % 5 == 0" ), AddWeight("sm_weight", "1."),AddWeight("resampling_weight", "5.0")]) # multiply by 5 to get the right normalization
hook_antififth = Prepend( [Cut("even",  "event % 5 != 0" ), AddWeight("sm_weight", "1."),AddWeight("resampling_weight", "0.1*5/4")]) # multiply by 5/4 to get the right normalization, by 0.1 because we will use it 10 times


if runSnapshot:


    
    all_data=[
        Process( "TTLL_CPV_train",     [ MCSample( "TTLL_CPV", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[hook_even], suffix="train", genSumWeightName="LHEReweightingSumw[81]*genEventSumw")]),
        Process( "TZQ_CPV_train",      [ MCSample( "TZQ_CPV", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[hook_even], suffix="train", genSumWeightName="LHEReweightingSumw[81]*genEventSumw")]),
        Process( "WZTo3LNu_pow_train", [ MCSample( "WZTo3LNu_pow", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[hook_antififth], suffix="train")]),
        Process( "TTLL_CPV_test",     [ MCSample( "TTLL_CPV", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[hook_odd], suffix="test", genSumWeightName="LHEReweightingSumw[81]*genEventSumw")]),
        Process( "TZQ_CPV_test",      [ MCSample( "TZQ_CPV", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[hook_odd], suffix="test", genSumWeightName="LHEReweightingSumw[81]*genEventSumw")]),
        Process( "WZTo3LNu_pow_test", [ MCSample( "WZTo3LNu_pow", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[hook_fifth], suffix="test")]), # no resampling in the test dataset 
    ]
    
    
    maker.book(all_data, lumi, cuts_3l,  Snapshot(skimpath, columnSel=inputVars+['ttZ_score', 'eraFlag', 'sm_weight', 'mcWeight', 'mcSampleWeight', 'resampling_weight']+["_input_weight_sm", "_input_weight_lin_ctZI", "_input_weight_lin_ctWI"], compression=None), eras=eras )
    report = maker.runSnapshots()

    
    print(f"Snapshoted")
    for key, snap in report:
        print("%-10s  %-20s : %10u entries  %9.3f GB   %s" % (key.process, key.sample, snap.entries, snap.size / (1024.**3), snap.fname))


elif runPlots:
    
    maker = Processor()

    all_data.extend( [
        Process( "TTLL_CPV_test",     [ MCSample( "TTLL_CPV", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[hook_odd, Append(AddWeight("linear", "10*_input_weight_lin_ctWI/_input_weight_sm"))], suffix="test", genSumWeightName="LHEReweightingSumw[81]*genEventSumw")], signal=True, fillColor=ROOT.kBlue),
        Process( "TZQ_CPV_test",      [ MCSample( "TZQ_CPV", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[hook_odd, Append(AddWeight("linear", "10*_input_weight_lin_ctWI/_input_weight_sm"))], suffix="test", genSumWeightName="LHEReweightingSumw[81]*genEventSumw")], signal=True, fillColor=ROOT.kRed),
        ])

    plots_3l=[ Plot(network.replace('-','m'), network.replace('-','m'), (10000,-0.5,0.5), logy=True, yMin=0.1) for network in networks ]
    maker.book(all_data  , lumi, cuts_3l  , plots_3l  , eras=eras, withUncertainties=False)
    results=maker.runPlots(mergeEras=True)
    PlotSetPrinter(topRightText="L = %(lumi).1f fb^{-1} (13 TeV)", showErrors=True, noStackSignals=True).printSet(results, "plots_snapshot/all",  maxRatioRange=(0.5,1.5), showRatio=True)
    maker.clear()



    for network in networks:
        tf=ROOT.TFile.Open(f"plots_snapshot/all/{network.replace('-','m')}.root")
        tzq_int=tf.Get("TZQ_CPV_test")
        for i in range(tzq_int.FindBin(0.)):
            tzq_int.SetBinContent(i,0)
        nq=40; prob=np.linspace(0,1,nq); q=np.linspace(0,1,nq)
        y=tzq_int.GetQuantiles(len(prob),q,prob)
        bins= [x for x in q][1:]
        bins= [-x for x in reversed(bins)] + [0.] + [x for x in bins]
        plots_3l.append( Plot(network.replace('-','m')+"_binned", network.replace('-','m'), bins, logy=True, yMin=0.1) )

    maker.book(all_data  , lumi, cuts_3l  , plots_3l  , eras=eras, withUncertainties=False)
    results=maker.runPlots(mergeEras=True)
    PlotSetPrinter(topRightText="L = %(lumi).1f fb^{-1} (13 TeV)", showErrors=True, noStackSignals=True).printSet(results, "plots_snapshot/all",  maxRatioRange=(0.5,1.5), showRatio=True)
    


elif testSignal:
    
    plots_3l = [
        Plot("totWeight", "0", (1,-0.5,0.5)),
        # Plot("nBJetLoose25", "nBJetLoose25", (5,-0.5,4.5)),
        # Plot("nBJetMedium25", "nBJetMedium25", (5,-0.5,4.5)),
        # Plot("nJet25", "nJet25", (5,-0.5,4.5)),
        # Plot("PuppiMET_pt", "PuppiMET_pt", (50,0.,200.)),
    ]

    maker = Processor()
    sm_weight=Append([AddWeight("sm_weight", "_input_weight_sm") ])
    all_data=[
        Process( "TTLL_CPV",     [ MCSample( "TTLL_CPV", P, xsec="xsec",genSumWeightName="LHEReweightingSumw[81]*genEventSumw",  eras=["2016", "2016APV", "2017", "2018"],hooks=[sm_weight])]),
        Process( "TZQ_CPV",      [ MCSample( "TZQ_CPV",  P, xsec="xsec",genSumWeightName="LHEReweightingSumw[81]*genEventSumw",  eras=["2016", "2016APV", "2017", "2018"],hooks=[sm_weight])]),
        Process( "ttZ_central" ,      [ MCSample( "TTZToLLNuNu_amc", P, xsec="0.281", eras=["2016", "2016APV", "2017", "2018"],hooks=[])]),
        Process( "tZq_central" ,      [ MCSample( "TZQToLL", P, xsec="xsec", eras=["2016", "2016APV", "2017", "2018"],hooks=[])]),
    ]

    
    maker.book(all_data  , lumi, cuts_3l  , plots_3l  , eras=['2016'], withUncertainties=False)
    results=maker.runPlots()
    PlotSetPrinter(topRightText="L = %(lumi).1f fb^{-1} (13 TeV)", showErrors=True).printSet(results, "plots_snapshot/{era}",  maxRatioRange=(0.5,1.5), showRatio=True) 


