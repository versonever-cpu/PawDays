/* Validate lab-report ownership before the existing empty-guest restore commits. */
(()=>{
 'use strict';
 const inspect=inspectGuestArchive;
 inspectGuestArchive=function(files){
  const result=inspect(files),documents=result.restoreDocs.map(d=>d.meta);
  for(const pet of result.data.pets){
   const profile=pet.profile_details||{};
   if(!Object.hasOwn(profile,'lab_reports'))continue;
   try{window.PawDaysLabReports.portable(profile.lab_reports,pet.id,{documents});}
   catch{throw Error(uiCopy('備份裡的檢驗報告格式或毛孩歸屬不正確，尚未還原任何資料。','The backup contains invalid lab reports or references belonging to another pet. Nothing has been restored.'));}
  }
  return result;
 };
})();
