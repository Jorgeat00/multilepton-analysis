import ROOT 
import CMGRDF
from CMGRDF import Cut, AddWeight, Data, DataSample, MCSample, DataDrivenSample, Process, Define
from utils.dataDriven import FlipRateDefine, FakeRateDefine


P0="/data/sesanche/NanoTrees_forCMGRDF_100524_summerstudent/"
P = P0 + "/{era}/{name}.root"
PFs   = [ ] 
PMCs = [ ] 

data_2lss=[]
data_3l  =[]


prompt_processes = {
    "Rares" : ( [ ( x, "xsec") for x in "VHToNonbb,TTTT,TTWH,TZQToLL,WWW,WWZ,WZG,WZZ,ZZZ,tWll_tlep_wlep,tWll_tlep_whad,tWll_thad_wlep".split(",")], ROOT.kAzure-9), # GGHZZ4L,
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
data_samples['2018']=    [(f"{pd}_Run2018{era}_UL18_GT36", era)   for pd in ["DoubleMuon", "SingleMuon", "MuonEG", "EGamma"] for era in ['A', 'B', 'C', 'D']] 
data_samples['2017']=    [(f"{pd}_Run2017{era}_UL2017", era)        for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['B', 'C', 'D', 'E', 'F']]
data_samples['2016']=    [(f"{pd}_Run2016{era}_UL16", era)        for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['F', 'G', 'H']]
data_samples['2016APV']= [(f"{pd}_Run2016{era}_HIPM_UL16",era[0]) for pd in ["DoubleEG", "DoubleMuon", "MuonEG", "SingleElectron", "SingleMuon"] for era in ['Bv2', 'C', 'D', 'E', 'F']]

conversion_samples=["TTGJets", "TGJets_lep",   "DYJetsToLL_M50"] # "WGToLNuG", , "DYJetsToLL_M10to50_LO" "ZGTo2LG",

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


for era in '2018', '2017', '2016', '2016APV':

    flipRate=CMGRDF.modifiers.Append( FlipRateDefine( era=era ))
    fakeRate_2lss=CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=2, doSyst=True ))
    fakeRate_3l  =CMGRDF.modifiers.Append( FakeRateDefine( era=era, nlep=3, doSyst=True ))
    fakeRateWeight_2lss=CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_2l", onData=False, onDataDriven=True, onMC=True))
    fakeRateWeight_3l  =CMGRDF.modifiers.Append( AddWeight("frWeight", "fake_rate_weight_3l", onData=False, onDataDriven=True, onMC=True))

    for_data=[]
    for_flips=[]
    for_fakes_2lss=[]; for_fakes_3l=[]
    for sample,subera in data_samples[era]:
        for_data.append(  DataSample( sample, P, friends=PFs, eras=[era], subera=subera ))
        for_flips      .append( DataDrivenSample( sample, P, friends=PFs, eras=[era], subera=subera, weight="flip_rate_weight", hooks=[flipSign,flipRate]))
        for_fakes_2lss .append( DataDrivenSample( sample, P, friends=PFs, eras=[era], weight="1", subera=subera, hooks=[applRegion_2lss,fakeRate_2lss,fakeRateWeight_2lss], suffix="_AR" ))
        for_fakes_3l   .append( DataDrivenSample( sample, P, friends=PFs, eras=[era], weight="1", subera=subera, hooks=[applRegion_3l  ,fakeRate_3l  ,fakeRateWeight_3l, ], suffix="_AR" ) )

    
    data_2lss.append( Data( for_data )  )
    data_3l  .append( Data( for_data ) )


    data_2lss.append( Process( "Flips", for_flips , fillColor=ROOT.kBlack,fillStyle=3006))

    for proc in prompt_processes:
        data_2lss.append( Process( proc, [MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], hooks=[prompt_2lss_selection], genSumWeightName=sample[2] if len(sample) ==3 else "_auto_") for sample in prompt_processes[proc][0]], fillColor=prompt_processes[proc][1]))
        data_3l  .append( Process( proc, [MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], hooks=[prompt_3l_selection]  , genSumWeightName=sample[2] if len(sample) ==3 else "_auto_") for sample in prompt_processes[proc][0]], fillColor=prompt_processes[proc][1])) 
    
    
    prompt_sub_2lss=[]; prompt_sub_3l=[]
    for proc in prompt_processes:
        for sample in prompt_processes[proc][0]:
            prompt_sub_2lss.append( MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], hooks=[applRegion_2lss,fakeRate_2lss,fakeRateWeight_2lss,negativeWeight, prompt_2lss_selection], genSumWeightName=sample[2] if len(sample) ==3 else "_auto_", suffix="_AR") )
            prompt_sub_3l  .append( MCSample( sample[0], P, friends=PFs+PMCs, xsec=sample[1], eras=[era], hooks=[applRegion_3l,fakeRate_3l,fakeRateWeight_3l,negativeWeight, prompt_3l_selection], genSumWeightName=sample[2] if len(sample) ==3 else "_auto_", suffix="_AR") )



    #break    
    data_2lss.append( Process( "Fakes",
                               for_fakes_2lss + prompt_sub_2lss , fillColor=ROOT.kBlack,fillStyle=3005))  
    data_3l  .append( Process( "Fakes",
                               for_fakes_3l   + prompt_sub_3l , fillColor=ROOT.kBlack,fillStyle=3005))
    
    

    data_2lss.append( Process( "Conversions", [MCSample(sample,  P, friends=PFs+PMCs, xsec="xsec", eras=[era], hooks=[conv_2lss_selection], suffix="_conv") for sample in conversion_samples], fillColor=ROOT.kOrange))
    data_3l  .append( Process( "Conversions", [MCSample(sample,  P, friends=PFs+PMCs, xsec="xsec", eras=[era], hooks=[conv_3l_selection], suffix="_conv")   for sample in conversion_samples], fillColor=ROOT.kOrange))



