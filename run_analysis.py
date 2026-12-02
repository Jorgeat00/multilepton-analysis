##This is the main code to run your analysis for your final project.
##If you have any questions, you can write me here:
## ---------- miguel.obeso.menendez@cern.ch ----------- ##

import CMGRDF
import sys
from utils.plots import plots, plots_2l, plots_3l
import ROOT

from optparse import OptionParser


#Here we import the different list of cuts that we are going to use.
from utils.cuts import cuts_3l, cuts_ttbar #Feel free to add any cut collection.


#Some things that you might need in the future
from CMGRDF.stat import DatacardWriter
from CMGRDF.utils import MultiKey


#This parser is created in order to define the parameters for runing the analysis
def add_parsing_opts():
    """ Function with base parsing arguments used by any script """
    parser = OptionParser(usage = "python3 run_analysis.py [options]",
                          description = "Main options to run your analysis.")
    parser.add_option("--year", dest = "year", default = "2022",
                          help = "Production year.")
    parser.add_option("--ncores", dest = "ncores", default = 8,
                          type = int, help = "Number of cores to use in MT mode.")
    parser.add_option("--verbosity", action = "store_true", default = False,
                          help = "Activate the verbosity mode.")
    parser.add_option("--region", dest = "region", default = "",
                          type = str, help = "Define the region of the analysis that you want to perform.")
    parser.add_option("--outpath", dest = "outpath", default = "plots/",
                          type = str, help = "The folder in which you want to save the output.")
    return parser.parse_args()

if __name__ == "__main__":

    opts, args = add_parsing_opts()
    
    #Here we import the datafiles:
    from data.datasets import data, samples

    #Takes the value defined in ncores and sets it::
    ROOT.EnableImplicitMT( opts.ncores )
    #Declare some functions from a .cc file that are used in common_selection for the object definition
    ROOT.gInterpreter.Declare( open( "functions.cc").read() )

    addData=True

    #If we want to enable ROOT verbosity, you can activate this flag:
    if opts.verbosity:
        verbosity = ROOT.Experimental.RLogScopedVerbosity(ROOT.Detail.RDF.RDFLogChannel(), ROOT.Experimental.ELogLevel.kInfo)
    else:
        pass

    #Here we define the different set of eras for 2022 and 2023 with the corresponding luminosity:
    year_configs = {  #Years and the corresponding luminosity
        "all_22": (["2022", "2022EE"], {'2022': 8.0, "2022EE": 26.7}),
        "2022": (["2022"], {'2022': 8.0}),
        "2022EE": (["2022EE"], {"2022EE": 26.7}),
        "2023": (["2023"], {"2023": 17.8}),
        "2023BPix": (["2023BPix"], {"2023BPix": 9.5}),
        "all_23": (["2023", "2023BPix"], {"2023": 17.8, "2023BPix": 9.5}),
        "all": (["2022", "2022EE", "2023", "2023BPix"], {'2022': 8.0, "2022EE": 26.7, "2023": 17.8, "2023BPix": 9.5})
    }

    #It reads the --year option and retrieves the values from the dictionary above :)
    if opts.year in year_configs:
        eras, lumi = year_configs[opts.year]
    else:
        print("WARNING: The selected era does not exist.")

    maker = CMGRDF.processor.Processor()

    ### --- Define here the region and flow to study --- ###

    region_configs = { # Flow -- Data -- Plots -- Card variable -- FancyLabel
        
        #Region                        flow   cuts     MCsamples+data  plots to draw 
        "ttbar"    : (CMGRDF.flow.Flow("ttbar", cuts_ttbar), samples + data, plots+plots_2l, "lep1_pt", "ttbar"), 
    }

    #We define these to lists. The regions in "signal_regions" are drawn with no ratio and no data.
    #The regions in other_regions are drawn with ratio and data.
    signal_regions = []
    other_regions = ["ttbar"]

    if opts.region in region_configs:
        
        #Take the variables from the definition of the region
        flow, samples, plot_list, key_name,fancyLabel = region_configs[opts.region]

        #We define a "book" with all the info to run it (samples, cuts, data...)
        maker.book(samples, lumi, flow, plot_list, eras=eras, withUncertainties=True)
        
        #Print the plots and apply configuration options:
        results = maker.runPlots(True, True)
        plotter = CMGRDF.plots.PlotSetPrinter(
            topRightText="L = %(lumi).1f fb^{-1} (13.6 TeV)",
            showErrors=True, legendColumns=2, legendWidth=0.3, legendTextSize=0.03, extraLabel=fancyLabel
        )
        plotter.printSet(
            results, str(opts.outpath) + "/" + "{flow}" + "/" + str(opts.year), #outpath to save it
            maxRatioRange=(0.2, 1.8), fixRatioRange=True,
            showRatio=(opts.region not in (signal_regions))
        )
