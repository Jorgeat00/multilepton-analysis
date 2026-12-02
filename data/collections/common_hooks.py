from CMGRDF.flow import Cut, AddWeight, Define, AddWeightUncertainty, ReDefine
from CMGRDF.modifiers import Append, Prepend, Replace

def makeMCs(names, hooks, eras,P):
    ret = []
    if isinstance(names, str):
        names = [names]
    for name in names:
        if isinstance(name, tuple):  # name & eras
            ret += makeMCs([name[0]], hooks, eras=[*name[1:]])
        elif isinstance(name, list):
            ret += makeMCs(name, hooks, eras=eras)
        else:
            ret.append(MCSample(name, P, xsec="xsec", eras=eras, hooks=hooks))
    return ret


flipChange = Replace( Define("LepFO2_charge", "-LepFO_charge[1]"), name='LepFO2_charge')
flipChange2 = Replace( Define("LepFO2_charge", "LepFO_charge[1]"), name='LepFO2_charge')

applRegion_2lss=Replace( Cut("application_region", "!(LepFO_isTight[0] && LepFO_isTight[1])"), name="TT")
applRegion_3l  =Replace( Cut("application_region", "!(LepFO_isTight[0] && LepFO_isTight[1] && LepFO_isTight[2])"), name="TTT")
negativeWeight=Append( AddWeight("negWeight", "-1", onData=False, onDataDriven=False, onMC=True))

chargemisID_weights = {
    "2022"  : "1.54",
    "2022EE": "1.53",
    "2023"  : "1.61",
    "2023BPix": "1.61",
}

lepton_gen_flags = [
    Define( "LepFO_isMatchRightCharge", "((LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)) & (isMatchCharge(LepFO_pdgId,LepFO_genPartIdx,GenPart_pdgId))" ),
    Define( "LepFO_mcMatchId", "(LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)"),
    Define( "LepFO_mcPromptGamma", "LepFO_genPartFlav==22"),
]

prompt_2l_selection   = Append( lepton_gen_flags + [Cut("gen_prompt_2l"  , "(LepFO_mcMatchId[0]!=0) && (LepFO_mcMatchId[1]!=0)")])
prompt_2lss_selection = Append( lepton_gen_flags + [Cut("gen_prompt_2lss", "(LepFO_isMatchRightCharge[0]!=0) && (LepFO_isMatchRightCharge[1]!=0)")])
nonprompt_2lss_selection = Append( lepton_gen_flags + [Cut("gen_nonprompt_2lss", "(LepFO_isMatchRightCharge[0]==0) || (LepFO_isMatchRightCharge[1]==0)")])
prompt_3l_selection   = Append( lepton_gen_flags + [Cut("gen_prompt_3l"  , "(LepFO_mcMatchId[0]!=0) && (LepFO_mcMatchId[1]!=0)  && (LepFO_mcMatchId[2]!=0)")])
nonprompt_3l_selection = Append( lepton_gen_flags + [Cut("gen_nonprompt_3l", "(LepFO_mcMatchId[0]==0) || (LepFO_mcMatchId[1]==0) || (LepFO_mcMatchId[2]==0)")])
prompt_4l_selection   = Append( lepton_gen_flags + [Cut("gen_prompt_4l"  , "(LepFO_mcMatchId[0]!=0) && (LepFO_mcMatchId[1]!=0)  && (LepFO_mcMatchId[2]!=0) && (LepFO_mcMatchId[3]!=0)")])

conv_2lss_selection = Append( lepton_gen_flags + [Cut("gen_conv_2lss", "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1)")])
conv_2l_selection = conv_2lss_selection
conv_3l_selection   = Append( lepton_gen_flags + [Cut("gen_conv_3l"  , "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1) | (LepFO_mcPromptGamma[2]==1)")])
conv_4l_selection   = Append( lepton_gen_flags + [Cut("gen_conv_4l"  , "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1) | (LepFO_mcPromptGamma[2]==1) | (LepFO_mcPromptGamma[3]==1)")])


closure_2lss_selection = Append( lepton_gen_flags + [Cut("gen_prompt_2lss", "(LepFO_isMatchRightCharge[0]!=0) | (LepFO_isMatchRightCharge[1]!=0)")])


#####################################################################################################################################################

#ISR uncorrelated between processes
isr_ttw=[AddWeightUncertainty("ttW_ISR", "PSWeight[0]", "PSWeight[2]")]
isr_tth=[AddWeightUncertainty("ttH_ISR", "PSWeight[0]", "PSWeight[2]")]
isr_ttz=[AddWeightUncertainty("ttZ_ISR", "PSWeight[0]", "PSWeight[2]")]
isr_tzq=[AddWeightUncertainty("tZq_ISR", "PSWeight[0]", "PSWeight[2]")]

#FSR correlated between processes
fsr_common=[AddWeightUncertainty("ps_fsr", "PSWeight[1]", "PSWeight[3]")] # FSR

#PDFs, alphas and scales:

#pdfs_common = [AddWeightUncertainty(f"pdf_{i}", f"1./(max(0.95f,min(1.05f,LHEPdfWeight[{i}]))*genWeightSum/LHEPdfSumw_{i})", f"max(0.95f,min(1.05f,LHEPdfWeight[{i}]))*genWeightSum/LHEPdfSumw_{i}") for i in range(1,101)]
#alphaS = [AddWeightUncertainty(f"alpha1", f"1./(max(0.95f,min(1.05f,LHEPdfWeight[101]))*genWeightSum/LHEPdfSumw_101)", f"max(0.95f,min(1.05f,LHEPdfWeight[101]))*genWeightSum/LHEPdfSumw_101")]+[AddWeightUncertainty(f"alpha2", f"1./(max(0.95f,min(1.05f,LHEPdfWeight[102]))*genWeightSum/LHEPdfSumw_102)", f"max(0.95f,min(1.05f,LHEPdfWeight[102]))*genWeightSum/LHEPdfSumw_102")]

#scales_ttw = [AddWeightUncertainty(f"QCDscale_ren_ttW", "LHEScaleWeight[6]*genWeightSum/LHEScaleSumw_6", "LHEScaleWeight[1]*genWeightSum/LHEScaleSumw_1")]+[AddWeightUncertainty(f"QCDscale_fac_ttW", "LHEScaleWeight[4]*genWeightSum/LHEScaleSumw_4", "LHEScaleWeight[3]*genWeightSum/LHEScaleSumw_3")] #does not contain nominal value
#scales_tth = [AddWeightUncertainty(f"QCDscale_ren_ttH", "LHEScaleWeight[7]*genWeightSum/LHEScaleSumw_7", "LHEScaleWeight[1]*genWeightSum/LHEScaleSumw_1")]+[AddWeightUncertainty(f"QCDscale_fac_ttH", "LHEScaleWeight[5]*genWeightSum/LHEScaleSumw_5", "LHEScaleWeight[3]*genWeightSum/LHEScaleSumw_3")]
#scales_ttz = [AddWeightUncertainty(f"QCDscale_ren_ttZ", "LHEScaleWeight[7]*genWeightSum/LHEScaleSumw_7", "LHEScaleWeight[1]*genWeightSum/LHEScaleSumw_1")]+[AddWeightUncertainty(f"QCDscale_fac_ttZ", "LHEScaleWeight[5]*genWeightSum/LHEScaleSumw_5", "LHEScaleWeight[3]*genWeightSum/LHEScaleSumw_3")]
#scales_tzq = [AddWeightUncertainty(f"QCDscale_ren_tZq", "LHEScaleWeight[6]*genWeightSum/LHEScaleSumw_6", "LHEScaleWeight[1]*genWeightSum/LHEScaleSumw_1")]+[AddWeightUncertainty(f"QCDscale_fac_tZq", "LHEScaleWeight[4]*genWeightSum/LHEScaleSumw_4", "LHEScaleWeight[3]*genWeightSum/LHEScaleSumw_3")] #does not contain nominal value

#Texting pdf in quadrature mode :D
pdf = [AddWeightUncertainty(f"pdf", "sqrt("+"+".join([f"(LHEPdfWeight[{i}])*(LHEPdfWeight[{i}])" for i in range(100)])+"/100)")]+[AddWeightUncertainty("pdf_alphas1", "LHEPdfWeight[101]")]+[AddWeightUncertainty("pdf_alphas2", "LHEPdfWeight[102]")]

quad_terms =" + ".join([f"pow(LHEPdfWeight[{i}] /LHEPdfWeight[0] - 1.f, 2.f)" for i in range(1, 101)])
quad_expr = f"sqrt({quad_terms})"
pdf2= [AddWeightUncertainty("pdf_quad", f"1.f/(1.f + ({quad_expr}))", f"(1.f + ({quad_expr}))")]

