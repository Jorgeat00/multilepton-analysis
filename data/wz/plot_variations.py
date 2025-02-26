""" 
Simple macro to remake plots in a CMS-paper-like style
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from utils.auxiliars import color_msg
import auxiliars.oviedo_canvas as cv
from auxiliars.auxiliars import integrate
import argparse
import itertools 
from data.wz.datasets_wz import list_of_processes
import ROOT as r
from copy import deepcopy
from data.wz.plots_wz import plots_wz

r.gStyle.SetOptStat(0)
r.gROOT.SetBatch(1)
r.gStyle.SetPadTickX(1)
r.gStyle.SetPadTickY(1)


"""
CONFIGURATIONS: This is WZ analysis specific
"""

channel_labels = {
    "eee" : "eee",
    "eem" : "eem",
    "mme" : "mme",
    "mmm" : "mmm",
    "inclusive" : ""
}

region_labels = {
    "srwz" : "WZ SR",
    "crzz" : "ZZ CR",
    "crtt" : "t#bar{t}Z CR",
    "crconv" : "X#gamma CR"
}

lumi_labels = {
    "2022PreEE" : 8.0,
    "2022PostEE" : 26.7,
    "all" : 34.7
}

        # >> Keep here your spams
spams = {
    "lumi" : {
        "text" : "__LUMI__ fb^{-1} (13.6 TeV)",
        "x0"   : .65,
        "y0"   : .963,
        "x1"   : .975,
        "y1"   : .99,
        "textsize" : 22
    },
    "cmsprel" : {
        # With preliminary --- for PAS
        #"text" : "#splitline{#scale[1.2]{#bf{CMS}}}{#scale[1.0]{#it{Preliminary}}}",
        "text" : "#scale[1.2]{#bf{CMS}}#scale[1.0]{#it{Preliminary}}",
        "x0"   : .17,
        "y0"   : .963,
        "x1"   : .35,
        "y1"   : .99,
        "textsize" : 22
    },
    "region" : {
        "text" : '#splitline{#scale[1.2]{__REGIONLABEL__}}{#scale[1.0]{__CHANNEL__}}',
        "x0"   : .75,
        "y0"   : .825,
        "x1"   : .90,
        "y1"   : .865,
        "textsize" : 22
    }
}


def add_parsing_options():
    parser = argparse.ArgumentParser()
    parser.add_argument('--inputFolder', '-i', dest = "inputFolder", required = True, help = "Path to the folder with the plots to be remade.")
    parser.add_argument('--outputFolder', '-o', dest = "outputFolder", default = "pretty_plots", help = "Path to the folder where to store the restyled plots.")
    return parser.parse_args()

def get_histograms( inputFile, processes, variableName ):
    """ Grab all histograms from fitDiagnostics and split them by channels """
    rfile = r.TFile.Open( inputFile )
    shapes = {}

    # Get all the histograms
    for proc, color in processes:
        h = rfile.Get( proc )
    
        # Style the histogram
        h.SetMarkerSize(0)
        h.SetLineWidth(1)
        h.GetXaxis().SetLabelSize(0)
        h.SetLineWidth(0)
        h.SetFillColor( color )

        shapes[ proc ] = h
        shapes[ proc ].SetDirectory( 0 )

    # Data comes in histogram, we want to convert it into a TGraph
    data_h = deepcopy( rfile.Get( "data".format( variableName ) ).Clone("data_obs") )
    data_gr = r.TGraphErrors( data_h.GetNbinsX() )
    for ibin in range(1, 1+data_h.GetNbinsX() ):
        data_gr.SetPoint(ibin-1, data_h.GetBinCenter(ibin), data_h.GetBinContent(ibin) )
        data_gr.SetPointError(ibin-1, 0, data_h.GetBinError(ibin) )

    # Now get the total histogram
    total = deepcopy( rfile.Get( "{0}_total".format(variableName) ).Clone("total") )
    return shapes, data_gr, total


if __name__ == "__main__":
    opts = add_parsing_options()
    inputFolder = opts.inputFolder
    outputFolder = opts.outputFolder


    # Get a list of MC processes
    processes = [ (procMetadata[ "procName" ], procMetadata[ "color" ]) for procMetadata in list_of_processes if not procMetadata["is_data"] ]

    color_msg( f"Reading plots from input folder: {inputFolder}", color = "green", indentlevel = 0 )
    regions = region_labels.keys()
    years = lumi_labels.keys()
    channels = channel_labels.keys()
    iterables = [ regions, years, channels ]
    combs = itertools.product( *iterables )
    
    for reg, year, ch in combs:
        full_inpath = f"{inputFolder}/{year}/{reg}/{ch}" 
        if not os.path.exists( full_inpath ): continue

        # Get the list of root files here
        rfiles = [ fil for fil in os.listdir( full_inpath ) if ".root" in fil ]
         
        # Now iterate over each root file
        for rfile in rfiles:

            """
            --------------------------------------------------------------
            FOR SOMEONE THAT JUST WANT PLOTS. THIS IS THE RELEVANT SNIPPET
            --------------------------------------------------------------
            """

            full_inpath_rfile = os.path.join( full_inpath, rfile )
            color_msg( f"Making plots from {full_inpath_rfile}", color = "blue", indentlevel = 1 )
            
            # Now read the rootfile
            variableName = rfile.replace(".root", "")
            procHistos, data, total = get_histograms( full_inpath_rfile, processes, variableName )
            cfgplot = plots_wz[ variableName ]

            # Now start plotting

            # :: Canvas
            c, p1, p2 = cv.new_canvas( "canvas_{0}".format( variableName ) )

            entries_legend = []

            # :: Stack
            hstack = r.THStack()
            for procName, procHisto in procHistos.items():
                hstack.Add( procHisto )
                entries_legend.append( (procHisto, procName, "f") )

            # :: Data and total
            entries_legend.append( (total, "Uncertainty", "ef") )
            entries_legend.append( (data, "Data", "pe") )

            # :: Legend
            corner = "TR"
            if hasattr(cfgplot, "legend"):
                corner = cfgplot.legend

            legend = cv.get_legend( entries_legend, corner )
            entries_legend.reverse()
            for entry in entries_legend:
                legend.AddEntry( entry[0], entry[1], entry[2] )


            # Now start drawing stuff

            # ------------- Upper pad
            p1.cd()
            cv.draw_stack( hstack, data, cfgplot )
            cv.draw_data( data )
            cv.draw_unc( total )
            legend.Draw("same")
    
            # Draw labels
            for spam, metaspam in spams.items():
                text = metaspam["text"]
                text = text.replace( "__LUMI__", "{0}".format(lumi_labels[year]))
                text = text.replace( "__REGIONLABEL__", "{0}".format(region_labels[reg]))
                text = text.replace( "__CHANNEL__", "{0}".format(channel_labels[ch]))
                cv.doSpam( text, metaspam["x0"], metaspam["y0"], metaspam["x1"], metaspam["y1"], textSize = metaspam["textsize"])

    
            p2.cd()
            ratio = deepcopy( data.Clone( "axis_{0}".format(variableName) ) )
            htotalErr, ratio = cv.draw_ratio( ratio, data, total, cfgplot )
            htotalErr.GetXaxis().SetTickLength(0.24 * (p2.GetWh() * p2.GetAbsHNDC()) / (p1.GetWh() * p1.GetAbsHNDC()))
    
            # For some reason root deletes these 
            htotalErr.Draw("e2")
            ratio.Draw("pe0 same")
    
            if not os.path.exists( outputFolder + "/{0}".format(year) ):
                os.system("mkdir -p {0}".format( outputFolder + "/{0}".format(year) ))
    
            c.SaveAs( os.path.join( outputFolder + "/{0}".format(year), "{0}.png".format( variableName)) )
            c.SaveAs( os.path.join( outputFolder + "/{0}".format(year), "{0}.eps".format( variableName)) )
            c.SaveAs( os.path.join( outputFolder + "/{0}".format(year), "{0}.pdf".format( variableName)) )
    

            


 
