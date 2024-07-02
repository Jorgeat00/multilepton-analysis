import ROOT 
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process, Define
from utils.dataDriven import FlipRateDefine, FakeRateDefine
from CMGRDF.cms.jmeUncertainties import JMEUncertaintiesDefine

P0="/eos/cms/store/cmst3/user/sesanche/NanoTrees_forCMGRDF_100524/"
P = P0 + "/{era}/{name}.root"
PFs   = [ ] 
PMCs = [ ] # P0 + f"/{{era}}/{friend}/{{name}}_Friend.root" for friend in [ '0_jmeUnc_v1', '2_btagSF_fixedWP', '2_scalefactors_lep'] ]

data_2lss=[]
data_3l  =[]


prompt_processes = {
    "Rares" : ( [ ( x, "xsec") for x in "GGHZZ4L,VHToNonbb,TTTT,TTWH,TZQToLL,WWW,WWZ,WZG,WZZ,ZZZ,tWll_tlep_wlep,tWll_tlep_whad,tWll_thad_wlep".split(",")], ROOT.kAzure-9),
    "ttH"   : ( [ ("TTHnobb_fxfx", "xsec")], ROOT.kOrange+10),
    "TTWW"  : ( [ ("TTWW", "0.006981")], ROOT.kGreen),
    "TTZ"   : ( [ ("TTZToLLNuNu_amc", "0.281"), ( "TTZToLLNuNu_m1to10", "0.082"), ( "TTSemi_pow", "xsec"), ("TTLep_pow", "xsec")], ROOT.kSpring+2),  
    "TTW"   : ( [ ("TTWToLNu_fxfx", "0.1960"), ( "TTWJetsToLNu_EWK_5f_NLO","xsec")], ROOT.kGreen-5),
    "WZ"    : ( [ ("WZTo3LNu_fxfx","5.28") ], ROOT.kViolet-4),
    "ZZ"    : ( [ ("ZZTo4L","xsec")], ROOT.kViolet-4),
    "tHq"   : ( [ ("THQ_ctcvcp", "0.07096*LHEReweightingWeight[11]", "LHEReweightingSumw[11]/LHEScaleSumw[4]*genEventSumw")], ROOT.kBlue),
    "tHW"   : ( [ ("THW_ctcvcp", "0.01561*LHEReweightingWeight[11]", "LHEReweightingSumw[11]/LHEScaleSumw[4]*genEventSumw")], ROOT.kOrange+8),
}

data_samples={}
data_samples['2018']= [f"{pd}_Run2018{era}_UL18" for pd in ["DoubleMuon", "SingleMuon", "MuonEG", "EGamma"] for era in ['A', 'B', 'C', 'D']] 
data_samples['2017']= [f"{pd}_Run2017{era}_UL17" for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['B', 'C', 'D', 'E', 'F']]
data_samples['2016']= [f"{pd}_Run2016{era}_UL16" for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['F', 'G', 'H']]
data_samples['2016APV']= [f"{pd}_Run2016{era}_HIPM_UL16" for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['Bv2', 'C', 'D', 'E', 'F']]

conversion_samples=["TTGJets", "TGJets_lep",  "ZGTo2LG", "DYJetsToLL_M50"] # "WGToLNuG", , "DYJetsToLL_M10to50_LO"

flipSign=CMGRDF.modifiers.Replace( Cut("opposite-sign", "LepFO_charge[0]*LepFO_charge[1] < 0"), name='same-sign')

applRegion_2lss=CMGRDF.modifiers.Replace( Cut("application_region", "!(LepFO_isTight[0] && LepFO_isTight[1])"), name="TT")
applRegion_3l  =CMGRDF.modifiers.Replace( Cut("application_region", "!(LepFO_isTight[0] && LepFO_isTight[1] && LepFO_isTight[2])"), name="TTT")
negativeWeight=CMGRDF.modifiers.Append( AddWeight("negWeight", "-1", onData=False, onDataDriven=False, onMC=True))


lepton_gen_flags = [
    Define( "LepFO_isMatchRightCharge", "((LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)) & (isMatchCharge(LepFO_pdgId,LepFO_genPartIdx,GenPart_pdgId))" ),
    Define( "LepFO_mcMatchId", "(LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)"),
    Define( "LepFO_mcPromptGamma", "LepFO_genPartFlav==22"),
]

prompt_2lss_selection = CMGRDF.modifiers.Append( lepton_gen_flags + [Cut("gen_prompt_2lss", "(LepFO_isMatchRightCharge[0]!=0) && (LepFO_isMatchRightCharge[1]!=0)")])
prompt_3l_selection   = CMGRDF.modifiers.Append( lepton_gen_flags + [Cut("gen_prompt_3l"  , "(LepFO_mcMatchId[0]!=0) && (LepFO_mcMatchId[1]!=0)  && (LepFO_mcMatchId[2]!=0)")])
conv_2lss_selection = CMGRDF.modifiers.Append( lepton_gen_flags + [Cut("gen_conv_2lss", "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1)")])
conv_3l_selection   = CMGRDF.modifiers.Append( lepton_gen_flags + [Cut("gen_conv_3l"  , "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1) | (LepFO_mcPromptGamma[2]==1)")])

lowptinputs= [ Define( f'CorrT1METJet_{var}', '0.0*CorrT1METJet_rawPt') for var in ['neEmEF', 'chEmEF']] # these two are not in nano, so doing the same as in nanoaod-tools

for era in '2018', '2017', '2016', '2016APV':

    flipRate=CMGRDF.modifiers.Append( FlipRateDefine( era=era ))
    fakeRate_2lss=CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=2, doSyst=True ))
    fakeRate_3l  =CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=3, doSyst=True ))
    fakeRateWeight_2lss=CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_2l", onData=False, onDataDriven=True, onMC=True))
    fakeRateWeight_3l  =CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_3l", onData=False, onDataDriven=True, onMC=True))

    for_flips=[]
    for_fakes_2lss=[]; for_fakes_3l=[]
    for sample in data_samples[era]:
        subera=sample.split( era.replace("APV",""))[1][0]; print(subera)
        jme_sequences_data=lowptinputs+[Define(f"GenJet_{var}", "0*Jet_pt-99.") for var in [ 'pt', 'eta', 'phi', 'mass']] \
            + [Define( f"Jet_{var}", "0*Jet_pt -99.") for var in ['partonFlavour', 'genJetIdx']] \
            + [JMEUncertaintiesDefine(era, subera, isData=True, doMET=True  ,jetAlgo="AK4PFchs", suffix="data_%s_%s"%(era,subera)),
               JMEUncertaintiesDefine(era, subera, isData=True, doMET=False ,jetAlgo="AK4PFchs", suffix="data_jets_%s_%s"%(era,subera))]
        jme_sequences_data_hook=CMGRDF.modifiers.Insert(jme_sequences_data, before="Jet_isSelected")
    
        data_2lss      .append( Data( [ DataSample( sample, P, friends=PFs, eras=[era], hooks=[jme_sequences_data_hook] ) for sample in data_samples[era]]))
        data_3l        .append( Data( [ DataSample( sample, P, friends=PFs, eras=[era], hooks=[jme_sequences_data_hook] ) for sample in data_samples[era]]))
        for_flips      .append( DataDrivenSample( sample + "_forFlips", P, friends=PFs, eras=[era], weight="flip_rate_weight", hooks=[flipSign,flipRate,jme_sequences_data_hook]))
        for_fakes_2lss .append( DataDrivenSample( sample, P, friends=PFs, eras=[era], weight="1", hooks=[applRegion_2lss,fakeRate_2lss,fakeRateWeight_2lss,jme_sequences_data_hook], suffix="_AR" ))
        for_fakes_3l   .append( DataDrivenSample( sample, P, friends=PFs, eras=[era], weight="1", hooks=[applRegion_3l  ,fakeRate_3l  ,fakeRateWeight_3l,jme_sequences_data_hook  ], suffix="_AR" ) )

    data_2lss.append( Process( "Flips", for_flips , fillColor=ROOT.kBlack,fillStyle=3006))
    
    
    jme_sequences_mc = lowptinputs +  [ JMEUncertaintiesDefine(era,isData=False, doMET=True ,jetAlgo="AK4PFchs",suffix="mc_%s"%era, doSyst=True),
                                        JMEUncertaintiesDefine(era,isData=False, doMET=False,jetAlgo="AK4PFchs",suffix="mc_jets_%s"%era, doSyst=True)]
    jme_sequences_mc_hook=[CMGRDF.modifiers.Insert(jme_sequences_mc, before="Jet_isSelected")]
    prompt_sub_2lss=[]; prompt_sub_3l=[]
    for proc in prompt_processes:
        for sample in prompt_processes[proc][0]:
            prompt_sub_2lss.append( MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], hooks=[applRegion_2lss,fakeRate_2lss,fakeRateWeight_2lss,negativeWeight, prompt_2lss_selection, jme_sequences_mc_hook], genSumWeightName=sample[2] if len(sample) ==3 else "_auto_", suffix="_AR") )
            prompt_sub_3l  .append( MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], hooks=[applRegion_3l,fakeRate_3l,fakeRateWeight_3l,negativeWeight, prompt_3l_selection, jme_sequences_mc_hook], genSumWeightName=sample[2] if len(sample) ==3 else "_auto_", suffix="_AR") )


    data_2lss.append( Process( "Fakes",
                               for_fakes_2lss + prompt_sub_2lss , fillColor=ROOT.kBlack,fillStyle=3005))  
    data_3l  .append( Process( "Fakes",
                               for_fakes_3l   + prompt_sub_3l , fillColor=ROOT.kBlack,fillStyle=3005))
    
    

    data_2lss.append( Process( "Conversions", [MCSample(sample,  P, friends=PFs+PMCs, xsec="xsec", eras=[era], hooks=[conv_2lss_selection,jme_sequences_mc_hook], suffix="_conv") for sample in conversion_samples], fillColor=ROOT.kOrange))
    data_3l  .append( Process( "Conversions", [MCSample(sample,  P, friends=PFs+PMCs, xsec="xsec", eras=[era], hooks=[conv_3l_selection,jme_sequences_mc_hook], suffix="_conv")   for sample in conversion_samples], fillColor=ROOT.kOrange))


    for proc in prompt_processes:
        data_2lss.append( Process( proc, [MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], hooks=[prompt_2lss_selection,jme_sequences_mc_hook], genSumWeightName=sample[2] if len(sample) ==3 else "_auto_") for sample in prompt_processes[proc][0]], fillColor=prompt_processes[proc][1]))
        data_3l  .append( Process( proc, [MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], hooks=[prompt_3l_selection,jme_sequences_mc_hook]  , genSumWeightName=sample[2] if len(sample) ==3 else "_auto_") for sample in prompt_processes[proc][0]], fillColor=prompt_processes[proc][1])) 

