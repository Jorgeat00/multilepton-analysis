""" Declare the uncertainties to be considered in the analysis """
from CMGRDF import NormUncertainty


def get_norm_uncertainties( eras ):
    """ List of uncertainties and to which dataset they affect """
    
    # List of uncertainties to be included in all processes
    commonUncertainties = [
        NormUncertainty( "CMS_luminosity_2022", 1.014, eras = eras )
    ]
    
    procUncertainties = {
        "WZ" : [], # Taken from fit
        "ZZ" : [], # Taken from fit
        "ttX" : [], # Taken from fit
        "X+g" : [], # Taken from fit
        "Nonprompt" : [ NormUncertainty( "CMS_SMP24005_nonpromptnorm", 1.3, eras = eras) ],
        "tZq" : [ NormUncertainty( "CMS_SMP24005_tzqnorm", 1.15, eras = eras) ],
        "VVV" : [ NormUncertainty( "CMS_SMP24005_vvvnorm", 1.5, eras = eras) ],
        "VH" : [ NormUncertainty( "CMS_SMP24005_vhnorm", 1.25, eras = eras) ]
    }
    
    return commonUncertainties, procUncertainties