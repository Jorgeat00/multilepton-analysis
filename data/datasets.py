import ROOT 
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process
from utils.dataDriven import FlipRateDefine, FakeRateDefine

P0 ="/eos/cms/store/user/sesanche/NanoTrees_UL_v2_060422_newfts_skim2lss/"
P = P0 + "/{era}/{name}.root"
PFs   = [ P0 + f"/{{era}}/{friend}/{{name}}_Friend.root" for friend in [ '1_recl'  ]]
PMCs = [ P0 + f"/{{era}}/{friend}/{{name}}_Friend.root" for friend in [ '0_jmeUnc_v1', '2_btagSF_fixedWP', '2_scalefactors_lep'] ]

data_2lss=[]
data_3l  =[]

prompt_processes = {
    "Rares" : ( [ ( x, "xsec") for x in "GGHZZ4L,VHToNonbb,TTTT,TTWH,TZQToLL,tWll_tlep_wlep,tWll_tlep_whad,tWll_thad_wlep,WWW,WWZ,WZG,WZZ,ZZZ".split(",")], ROOT.kAzure-9),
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

conversion_samples=["TTGJets", "TGJets_lep", "WGToLNuG", "ZGTo2LG", "DYJetsToLL_M50", "DYJetsToLL_M10to50_LO"]

flipSign=CMGRDF.modifiers.Replace( Cut("opposite-sign", "LepGood_charge[iLepFO_Recl[0]]*LepGood_charge[iLepFO_Recl[1]] < 0"), name='same-sign')

applRegion_2lss=CMGRDF.modifiers.Replace( Cut("application_region", "!(LepGood_isLepTight_Recl[iLepFO_Recl[0]] && LepGood_isLepTight_Recl[iLepFO_Recl[1]])"), name="TT")
applRegion_3l  =CMGRDF.modifiers.Replace( Cut("application_region", "!(LepGood_isLepTight_Recl[iLepFO_Recl[0]] && LepGood_isLepTight_Recl[iLepFO_Recl[1]] && LepGood_isLepTight_Recl[iLepFO_Recl[2]])"), name="TTT")
negativeWeight=CMGRDF.modifiers.Append( AddWeight("negWeight", "-1", onData=False, onDataDriven=False, onMC=True))

for era in '2018', '2017', '2016', '2016APV':
    data_2lss.append( Data( [ DataSample( sample, P, friends=PFs, eras=[era] ) for sample in data_samples[era]]))
    data_3l  .append( Data( [ DataSample( sample, P, friends=PFs, eras=[era] ) for sample in data_samples[era]]))

    flipRate=CMGRDF.modifiers.Append( FlipRateDefine( era=era ))
    data_2lss.append( Process( "Flips",  [ DataDrivenSample( sample + "_forFlips", P, friends=PFs, eras=[era], weight="flip_rate_weight", hooks=[flipSign,flipRate] ) for sample in data_samples[era]], fillColor=ROOT.kBlack,fillStyle=3006))

    fakeRate_2lss=CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=2, doSyst=True ))
    fakeRate_3l  =CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=3, doSyst=True ))

    fakeRateWeight_2lss=CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_2l", onData=False, onDataDriven=True, onMC=True))
    fakeRateWeight_3l  =CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_3l", onData=False, onDataDriven=True, onMC=True))

    prompt_sub_2lss=[]; prompt_sub_3l=[]
    for proc in prompt_processes:
        for sample in prompt_processes[proc][0]:
            prompt_sub_2lss.append( MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], genWeightName="genWeight*(LepGood_isMatchRightCharge[iLepFO_Recl[0]] && LepGood_isMatchRightCharge[iLepFO_Recl[1]])", hooks=[applRegion_2lss,fakeRate_2lss,fakeRateWeight_2lss,negativeWeight], genSumWeightName=sample[2] if len(sample) ==3 else "_auto_") )
            prompt_sub_3l  .append( MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], genWeightName="genWeight*(LepGood_mcMatchId[iLepFO_Recl[0]]!=0 && LepGood_mcMatchId[iLepFO_Recl[1]]!=0 && LepGood_mcMatchId[iLepFO_Recl[2]]!=0)", hooks=[applRegion_3l,fakeRate_3l,fakeRateWeight_3l,negativeWeight], genSumWeightName=sample[2] if len(sample) ==3 else "_auto_") )


    data_2lss.append( Process( "Fakes",
                               [ DataDrivenSample( sample, P, friends=PFs, eras=[era], weight="1", hooks=[applRegion_2lss,fakeRate_2lss,fakeRateWeight_2lss] ) for sample in data_samples[era]] + prompt_sub_2lss , fillColor=ROOT.kBlack,fillStyle=3005))  
    data_3l  .append( Process( "Fakes",
                               [ DataDrivenSample( sample, P, friends=PFs, eras=[era], weight="1", hooks=[applRegion_3l  ,fakeRate_3l  ,fakeRateWeight_3l  ] ) for sample in data_samples[era]] + prompt_sub_3l , fillColor=ROOT.kBlack,fillStyle=3005))  



data_2lss.append( Process( "Conversions", [MCSample(sample,  P, friends=PFs+PMCs, xsec="xsec", eras=[era], genWeightName="genWeight*(((LepGood_mcMatchId[iLepFO_Recl[0]]==0 && LepGood_mcPromptGamma[iLepFO_Recl[0]]==1) || (LepGood_mcMatchId[iLepFO_Recl[1]]==0 && LepGood_mcPromptGamma[iLepFO_Recl[1]]==1)))") for sample in conversion_samples], fillColor=ROOT.kOrange))
data_3l  .append( Process( "Conversions", [MCSample(sample,  P, friends=PFs+PMCs, xsec="xsec", eras=[era], genWeightName="genWeight*((LepGood_mcMatchId[iLepFO_Recl[0]]==0 && LepGood_mcPromptGamma[iLepFO_Recl[0]]==1) || (LepGood_mcMatchId[iLepFO_Recl[1]]==0 && LepGood_mcPromptGamma[iLepFO_Recl[1]]==1) || (LepGood_mcMatchId[iLepFO_Recl[2]]==0 && LepGood_mcPromptGamma[iLepFO_Recl[2]]==1))") for sample in conversion_samples], fillColor=ROOT.kOrange))



for proc in prompt_processes:
    data_2lss.append( Process( proc, [MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], genWeightName="genWeight*(LepGood_isMatchRightCharge[iLepFO_Recl[0]] && LepGood_isMatchRightCharge[iLepFO_Recl[1]])", genSumWeightName=sample[2] if len(sample) ==3 else "_auto_") for sample in prompt_processes[proc][0]], fillColor=prompt_processes[proc][1]))
    data_3l  .append( Process( proc, [MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], genWeightName="genWeight*(LepGood_mcMatchId[iLepFO_Recl[0]]!=0 && LepGood_mcMatchId[iLepFO_Recl[1]]!=0 && LepGood_mcMatchId[iLepFO_Recl[2]]!=0)", genSumWeightName=sample[2] if len(sample) ==3 else "_auto_") for sample in prompt_processes[proc][0]], fillColor=prompt_processes[proc][1])) 

