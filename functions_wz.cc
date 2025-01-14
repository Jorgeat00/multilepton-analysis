#include <ROOT/RVec.hxx>


ROOT::RVec<bool> isLoose_wz( 
    const ROOT::RVec<float>& conept, 
    const ROOT::RVec<int>& etaSC, 
    const ROOT::RVec<float>& sip3d,
    const ROOT::RVec<float>& dxy,
    const ROOT::RVec<float>& dz,
    const ROOT::RVec<float>& miniPFRelIso_all, 
    const ROOT::RVec<int>& pdgId, 
    const ROOT::RVec<int>& lostHits, 
    const ROOT::RVec<int>& mediumId,
    const ROOT::RVec<int>& isGlobal,
    const ROOT::RVec<int>& isPFcand,
    const ROOT::RVec<int>& isTracker) {

    // Function to Define what a loose lepton is in the WZ analysis

    // common
    auto mask_loose = 
    ( conept > 10 ) &
    ( sip3d < 8 ) &
    ( abs(dxy) < 0.05 & abs(dz) < 0.1) & 
    ( miniPFRelIso_all < 0.4) &
    // Specific for lepton flavours
    (
        (abs(pdgId) == 13 & (abs(etaSC) < 2.4 & mediumId == 1 & (isGlobal | isTracker) & isPFcand)  ) | // Muons 
        (abs(pdgId) == 11 & (abs(etaSC) < 2.5 & lostHits <= 1 ) )  // electrons
    );
    return mask_loose; 
}

ROOT::RVec<float> LepJetBTag (
        const ROOT::RVec<float> &jetBTagDeepFlav,
        const ROOT::RVec<int> &Lep_sel,
        const ROOT::RVec<int> &Jet_sel,
        const ROOT::RVec<int> &lepjetIdx) {

  // Assign the btag score to the closest jet to a given lepton
  float dummyValue = -99;
  ROOT::RVec<float> lepBTag(Lep_sel.size(), dummyValue);
  unsigned int nJets = Jet_sel.size();
  for (size_t i = 0; i < Lep_sel.size(); i++) { // i++
       int jetIdx = lepjetIdx[i];
       if (jetIdx >= 0 && jetIdx < nJets) {
            lepBTag[i] = jetBTagDeepFlav[jetIdx]; //Jet_sel[jetIdx]
       }
  }
  return lepBTag;
}

ROOT::RVec<float> LepJetBTag_byDR (
        const ROOT::RVec<float> &jetBTagDeepFlav,
        const ROOT::RVec<float> &Lep_phi,
        const ROOT::RVec<float> &Lep_eta,
        const ROOT::RVec<float> &Jet_phi,
        const ROOT::RVec<float> &Jet_eta
        ) {

  // Assign the btag score to the closest jet to a given lepton
  float dummyValue = -1;
  ROOT::RVec<float> lepBTag(Lep_phi.size(), dummyValue);


  for (size_t i = 0; i < Lep_phi.size(); i++) { // i++
    int jbest = 99;
    float minDR2 = 200000;
    //std::cout << " Checking lepton: " << i << std::endl;
    //std::cout << "   - Starting best: " << jbest << " dR2: " << minDR2 << std::endl;
    for (unsigned j = 0; j < Jet_phi.size(); j++) {
      auto dR2 = deltaR2(Lep_eta[i], Lep_phi[i], Jet_eta[j], Jet_phi[j]);
      //std::cout << "   - Checking jet: " << j << " dR2: " << dR2 << std::endl;
      if ( dR2 < minDR2) {
        jbest = j;
        minDR2 = dR2;
        //std::cout << "     + New best: " << j << " dR2: " << dR2 << std::endl;
      }
    }
    //std::cout << "   - Finishing best: " << jbest << " dR2: " << minDR2 << std::endl;

    if (jbest != 99) { lepBTag[i] = jetBTagDeepFlav[jbest]; }
  }
  //std::cout << " end jet taggign ------------- " << std::endl;
  return lepBTag;
}


ROOT::RVec<bool> isFO_wz(  const ROOT::RVec<bool>& isLoose, const ROOT::RVec<float>& conePt, const ROOT::RVec<float>& jetBTagDeepFlav,
                            const ROOT::RVec<int>& pdgId, const ROOT::RVec<bool>& ttH_idEmu_cuts_E3,
                            const ROOT::RVec<float>& mvaTTH, const ROOT::RVec<float>& pt,
                            const ROOT::RVec<float>& jetRelIso, 
                            float bL, float bM,
                            const ROOT::RVec<int>& lostHits, const ROOT::RVec<int>& convVeto, float mvaelwp, float mvamuwp) {
  
    // Function to Define what a fakeable lepton is in the WZ analysis
    // Just return what is implemented in isFO_run3.

    auto djsmoothcut = smoothBFlav(0.9*pt*(1+jetRelIso), 20, 45, bL, bM);
    auto mask_common = ( (isLoose) & (conePt >= 15) );
    auto mask_el =  (abs(pdgId) == 11) & (ttH_idEmu_cuts_E3) & (lostHits == 0) & (convVeto != 0) & (jetBTagDeepFlav < bM) & ( mvaTTH > mvaelwp | jetRelIso < 0.7);
    auto mask_mu =  (abs(pdgId) == 13) & ( mvaTTH > mvamuwp | (jetRelIso < 0.5 & jetBTagDeepFlav < djsmoothcut)); 
    auto mask_fo = mask_common & (mask_el | mask_mu);

    return mask_fo;
} 


ROOT::RVec<bool> isTight_wz( const ROOT::RVec<bool>& isFO, const ROOT::RVec<int>& pdgId,
                               const ROOT::RVec<float>& mvaTTH, float mvaelwp, float mvamuwp, const ROOT::RVec<float>& jetBTagDeepFlav, float bM) {
  
    // Function to Define what a tight lepton is in the WZ analysis
    // Just return what is implemented in isTight_run3.
    // We implement it like this to have margin for further application of criteira at this level
    // without the need to modify central code.
    auto mask_tight = isTight_run3( isFO, pdgId, mvaTTH, mvaelwp, mvamuwp ) & (jetBTagDeepFlav < bM);
    return mask_tight;
}

int getUntagLep_WZ(
    const ROOT::RVecI &pdgIds,
    const int iZ1,
    const int iZ2,
    const int iLep) {

  // Function to return the untagged leptons in the WZ analysis 
  int countLep = 0; 
  int ret = 99; 
  //std::cout << "Z1 is " << iZ1 << "and Z2 is " << iZ2 << std::endl;
  for (int il = 0; il < pdgIds.size(); il++) {
        
    //std::cout << "    + Checking il: " << il << std::endl;
    //if ( il == iZ1 || il == iZ2 ) { std::cout << "    + This is either iZ1 or iZ2 so dont care: " << std::endl; continue; } // Skip if originating from the Z
    if ( il == iZ1 || il == iZ2 ) { continue; } // Skip if originating from the Z
    //if (countLep == iLep ) { std::cout << "    + Found the " << iLep << " particle that is not iZ1 or iZ2" << std::endl; ret = il; } // Continue if this is not the untagged lepton we want
    if (countLep == iLep ) { ret = il; } // Continue if this is not the untagged lepton we want
    countLep++;
  } 
  //std::cout << "W is " << ret << std::endl;
  return ret;
}

int printEvt( long int event, long int lumi, int run,  const ROOT::RVec<float>& lepPt, const ROOT::RVecI &pdgIds, const int iZ1, const int iZ2, const int iW, const ROOT::RVec<bool> isTight, const int sfos_size, const float m3L,  const float mZ1, const float puppimet, const float nBjet25){
  std::cout << event << "|" << lumi << "|" << run << "|";
 
  int nLeps = pdgIds.size();
  //for (int il = 0; il < nLeps; il++) { std::cout << lepPt[il] << "|" << pdgIds[il] << "|"; }
  std::cout << lepPt[iZ1] << "|" << lepPt[iZ2] << "|" << lepPt[iW] << "|";
  std::cout << pdgIds[iZ1] << "|" << pdgIds[iZ2] << "|" << pdgIds[iW] << "|";
  std::cout << isTight[iZ1] << "|" << isTight[iZ2] << "|" << isTight[iW] << "|";
  std::cout << sfos_size << "|" << m3L << "|" << mZ1 << "|" << puppimet << "|" << nBjet25 <<std::endl;
  //std::cout << iZ1 << "|" << iZ2 << "|" << iW << std::endl;
  return 1;
}


int printEvt_debug( long int event, long int lumi, int run,  const ROOT::RVec<bool>& isLoose, const ROOT::RVec<bool>& isFO, const ROOT::RVec<float>& conePt, const ROOT::RVec<float>& jetBTagDeepFlav,
                            const ROOT::RVec<int>& pdgId, const ROOT::RVec<bool>& ttH_idEmu_cuts_E3,
                            const ROOT::RVec<float>& mvaTTH, const ROOT::RVec<float>& pt,
                            const ROOT::RVec<float>& jetRelIso, 
                            float bL, float bM,
                            const ROOT::RVec<int>& lostHits, const ROOT::RVec<int>& convVeto, float mvaelwp, float mvamuwp,
                            const ROOT::RVec<float> &Jet_pt, 
                            const ROOT::RVec<float> &Jet_eta, const ROOT::RVec<float> &Jet_phi, const ROOT::RVec<float> &Jet_btagDeepFlavB, float nLepSel, float nFO) {
  std::cout << "Run: " << run << std::endl;;
  std::cout << "Event: " << event << std::endl;;
  std::cout << "lumi: " << lumi << std::endl;;

 
  int nLeps = pdgId.size();
  int nJets = Jet_phi.size();
  for (int il = 0; il < nLeps; il++) { std::cout << "nLepSel" << nLepSel << ":" << nLepSel << std::endl;}
  for (int il = 0; il < nLeps; il++) { std::cout << "nFO" << nFO << ":" << nFO << std::endl;}
  for (int il = 0; il < nLeps; il++) { std::cout << "IsLoose l_" << il << ":" << isLoose[il] << std::endl;}
  for (int il = 0; il < nLeps; il++) { std::cout << "IsFO l_" << il << ":" << isFO[il] << std::endl;}
  for (int il = 0; il < nLeps; il++) { std::cout << "Pt l_" << il << ":" << conePt[il] << std::endl;}
  for (int il = 0; il < nLeps; il++) { std::cout << "JetBTag l_" << il << ":" << jetBTagDeepFlav[il] << std::endl; }
  for (int il = 0; il < nLeps; il++) { std::cout << "mvaTTH l_" << il << ":" << mvaTTH[il] << std::endl; }
  for (int il = 0; il < nLeps; il++) { std::cout << "jetRelIso l_" << il << ":" << jetRelIso[il] << std::endl; }
  for (int il = 0; il < nLeps; il++) { std::cout << "lostHits l_" << il << ":" << lostHits[il] << std::endl; }
  for (int il = 0; il < nLeps; il++) { std::cout << "convVeto l_" << il << ":" << convVeto[il] << std::endl; }
  for (int ij = 0; ij < nJets; ij++) { std::cout << "pt j_" << ij << ":" << Jet_pt[ij] << std::endl; }
  for (int ij = 0; ij < nJets; ij++) { std::cout << "eta j_" << ij << ":" << Jet_eta[ij] << std::endl; }
  for (int ij = 0; ij < nJets; ij++) { std::cout << "phi j_" << ij << ":" << Jet_phi[ij] << std::endl; }
  for (int ij = 0; ij < nJets; ij++) { std::cout << "btag j_" << ij << ":" << Jet_btagDeepFlavB[ij] << std::endl; }
  std::cout << "-----------" << std::endl; 
  //std::cout << iZ1 << "|" << iZ2 << "|" << iW << std::endl;
  return 1;
}

ROOT::RVec<int> cleanByDR_best(const ROOT::RVec<float> &Jet_eta,
                          const ROOT::RVec<float> &Jet_phi,
                          const ROOT::RVec<float> &Lep_eta,
                          const ROOT::RVec<float> &Lep_phi,
                          const ROOT::RVec<int> &Lep_sel,
                          float minDR) {
  unsigned int nJets = Jet_eta.size();
  unsigned int nLeps = Lep_eta.size();
  float minDR2 = minDR * minDR;
  ROOT::RVec<int> mask(nJets, 1);
  int jbest = 99;

  for (unsigned i = 0; i < nLeps; i++) {
    if (!Lep_sel[i])
      continue;
    for (unsigned j = 0; j < nJets; j++) {
      auto dR2 = deltaR2(Lep_eta[i], Lep_phi[i], Jet_eta[j], Jet_phi[j]);
      if ( dR2 < minDR2) {

        // std::cout << "Before the best was index " << jbest << " and DR " << minDR2 << std::endl;
        jbest = j;
        minDR2 = dR2;
       // std::cout << "Now it is index " << jbest << " and DR " << minDR2 << std::endl;
      }
    }
  }
 // std::cout << " Cleaning index: " << jbest << std::endl;
 // std::cout << " ---- " << std::endl;
  if (jbest != 99) { mask[jbest] = 0; }
  return mask;
}
