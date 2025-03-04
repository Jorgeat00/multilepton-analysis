import CMGRDF
from CMGRDF import Cut, AddWeight, Define, AddWeightUncertainty, Process, MCSample

lepton_gen_flags = [
    Define( "LepFO_isMatchRightCharge", "((LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)) & (isMatchCharge(LepFO_pdgId,LepFO_genPartIdx,GenPart_pdgId))" ),
    Define( "LepFO_mcMatchId", "(LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)"),
    Define( "LepFO_mcPromptGamma", "LepFO_genPartFlav==22"),
]

flipSign = CMGRDF.modifiers.Replace( 
    Cut("opposite-sign", "LepFO_charge[0]*LepFO_charge[1] < 0"), 
    name = 'same-sign'
)

applRegion_2lss = CMGRDF.modifiers.Replace( 
    Cut("application_region", "!(LepFO_isTight[0] && LepFO_isTight[1])"), 
    name="TT"
)

applRegion_3l = CMGRDF.modifiers.Replace( 
    Cut("application_region", "!(LepFO_isTight[0] && LepFO_isTight[1] && LepFO_isTight[2])"), 
    name="TTT"
)

negativeWeight = CMGRDF.modifiers.Append( 
    AddWeight("negWeight", "-1", 
    onData=False, 
    onDataDriven = False, 
    onMC=True
    )
)


lepton_gen_flags = [
    Define( 
        "LepFO_isMatchRightCharge", 
        "((LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)) & (isMatchCharge(LepFO_pdgId,LepFO_genPartIdx,GenPart_pdgId))" 
    ),
    
    Define( 
        "LepFO_mcMatchId", 
        "(LepFO_genPartFlav==1) | (LepFO_genPartFlav == 15)"
    ),
    
    Define( 
        "LepFO_mcPromptGamma", 
        "LepFO_genPartFlav==22"
    ),
]

prompt_2lss_selection = CMGRDF.modifiers.Append( 
    lepton_gen_flags + [ Cut("gen_prompt_2lss", "(LepFO_isMatchRightCharge[0]!=0) && (LepFO_isMatchRightCharge[1]!=0)") ]
)

prompt_3l_selection = CMGRDF.modifiers.Append( 
    lepton_gen_flags + [Cut("gen_prompt_3l"  , "(LepFO_mcMatchId[0]!=0) && (LepFO_mcMatchId[1]!=0)  && (LepFO_mcMatchId[2]!=0)")]
)

prompt_4l_selection = CMGRDF.modifiers.Append( 
    lepton_gen_flags + [Cut("gen_prompt_4l"  , "(LepFO_mcMatchId[0]!=0) && (LepFO_mcMatchId[1]!=0)  && (LepFO_mcMatchId[2]!=0) && (LepFO_mcMatchId[2]!=0)")]
)

conv_2lss_selection = CMGRDF.modifiers.Append( 
    lepton_gen_flags + [Cut("gen_conv_2lss", "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1)")]
)

conv_3l_selection = CMGRDF.modifiers.Append( 
    lepton_gen_flags + [Cut("gen_conv_3l"  , "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1) | (LepFO_mcPromptGamma[2]==1)")]
)

conv_4l_selection = CMGRDF.modifiers.Append( 
    lepton_gen_flags + [Cut("gen_conv_4l"  , "(LepFO_mcPromptGamma[0]==1) | (LepFO_mcPromptGamma[1]==1) | (LepFO_mcPromptGamma[2]==1) | (LepFO_mcPromptGamma[3]==1)")]
)

fsr_common = [
    AddWeightUncertainty("FSR", "PSWeight[1]", "PSWeight[3]")
]
