import os
import ROOT

from CMGRDF.flow import Define, Vary
from CMGRDF.CorrectionlibFactory import CorrectionlibFactory
from CMGRDF.cms.eras import run2eras, run3eras
from CMGRDF import AddWeightUncertainty


corrname_map = {
    "2022":     "Collisions2022_355100_357900_eraBCD_GoldenJson",
    "2022EE":   "Collisions2022_359022_362760_eraEFG_GoldenJson",
    "2023":     "Collisions2023_366403_369802_eraBC_GoldenJson",
    "2023BPix": "Collisions2023_369803_370790_eraD_GoldenJson"
    }


class puWeightDefine( Define ):
    def __init__(self, doSyst, **options):
        if len(options['eras']) !=1:
            raise RuntimeError("Can only use PuWeightDefine for a single era")
        self.era=options['eras'][0]
        
        super().__init__(f"puWeight_fix",
                         f"puWeight_fix_{self.era}( Pileup_nTrueInt,<syst>)", #This collection already exists!!
                         onData=False, onDataDriven=False, **options)

        self._fname = f"data/corrections/PU/puWeights_{self.era}.json.gz"
        if self.era in corrname_map:
            self._corrname = corrname_map[self.era] #"Collisions2022_355100_357900_eraBCD_GoldenJson" #corrname_map[self.era]
        else:
            raise RuntimeError("The era is not defined in your corrections name map.")
        self.doSyst = doSyst
        self._init = False

    def init(self):
        #We load the Corrector
        puWeightCorrector = CorrectionlibFactory.loadCorrector( self._fname, self._corrname, check=True )[0]
        #Define my nominal value...
        if not hasattr(ROOT, f'puWeight_fix_<era>'):
            ROOT.gInterpreter.Declare('''float puWeight_fix_<era>(const float nvertex, std::string syst){
                float pu=1.;
                pu*=<CORRID>->evaluate({nvertex, syst});
                return pu;}'''.replace("<CORRID>", puWeightCorrector).replace("<era>", self.era))
        #Define my correccions up/down...
            ROOT.gInterpreter.Declare('''ROOT::RVec<float> puWeight_fix_<era>_syst( const float nvertex ){
        ROOT::RVec<float> ret={1.,1.};
        ret[0]=puWeight_fix_<era>(nvertex, "up");
        ret[1]=puWeight_fix_<era>(nvertex,"down");
        return ret;}'''.replace( "<era>", self.era))
            self._init=True
    def _attach( self, rdf, withUncertainties):
        if not self._init:
            self.init()
        try:
            rdf=rdf.Define(self.name, self.expr.replace("<syst>", '"nominal"'))
            if self.doSyst:
                rdf=rdf.Vary( self.name,
                              self.expr.replace(f"puWeight_fix_{self.era}", f"puWeight_fix_{self.era}_syst").replace(",<syst>", ""),
                              variationTags=['up', 'down'], variationName = f"CMS_pileup_{self.era}")

            return rdf
        except BaseException:
            print(f"ERROR attaching Define({self.name}, {self.expr}")
            raise

pu_sequences = [puWeightDefine(True, eras=[era]) for era in run3eras]
