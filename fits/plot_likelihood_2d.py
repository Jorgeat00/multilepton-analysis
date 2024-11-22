import ROOT 
import numpy as np 
import math 
import sys

ROOT.gStyle.SetOptStat(0)
ROOT.gROOT.SetBatch(True)
import cmsstyle as CMS

def make_2d_graph( filein ) :
    tf=ROOT.TFile.Open( filein )
    limit=tf.Get("limit") 
    npoints=limit.GetEntries()
    gr=ROOT.TGraph2D(npoints)
    for i,(event) in enumerate(limit):
        gr.SetPoint(i,event.ctWI,event.ctZI,2*event.deltaNLL)
    gr.SetDirectory(0)
    tf.Close()
    return gr 




gr_eq       =make_2d_graph( sys.argv[1] ) 
toplot=[]
limits=[(2.3, 1), (5.99,3)]


gr_eq.SetNpx(400)
gr_eq.SetNpy(400)
gr_eq.Draw()
histo=gr_eq.GetHistogram()

import numpy as np

for  limit, s in limits:
    histo_cont=histo.Clone()
    histo_cont.SetContour(1, np.array([limit]))
    histo_cont.SetLineColor(ROOT.kBlack)
    histo_cont.SetLineWidth(2)
    histo_cont.SetLineStyle( s ) 
    toplot.append( histo_cont ) 

iPos = 0 
CMS.SetEnergy("")
CMS.ResetAdditionalInfo()
CMS.SetLumi("140 fb^{-1} (13 TeV) + 35 fb^{-1} (13.6 TeV)",unit="")

canv = CMS.cmsCanvas('', -5, 5, -15, 15, 'c_{tW}^{I}', 'c_{tZ}^{I}', square = CMS.kSquare, with_z_axis=True)
canv.Draw()

CMS.SetAlternative2DColor( histo )
histo.Draw("colz,same") 

for p in toplot:
    p.Draw("cont1,same")

leg=ROOT.TLegend( 0.15, 0.15, 0.35, 0.25)
leg.SetTextSize(0.04 )
leg.AddEntry( toplot[0], "68% CL", "L")
leg.AddEntry( toplot[1], "95% CL", "L")
leg.SetFillColor(ROOT.kWhite)
leg.Draw("same") 
    
canv.SaveAs(f"{sys.argv[2]}.pdf") 
        

