from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
import shutil, pathlib
H=pathlib.Path(__file__).parent
def doc():
    d=Document(); s=d.styles['Normal']; s.font.name='Palatino Linotype'; s.font.size=Pt(11); s.element.rPr.rFonts.set(qn('w:eastAsia'),'Palatino Linotype')
    for sec in d.sections: sec.left_margin=sec.right_margin=Cm(2.2)
    return d
TITLE='Dust Warnings with Statistical Guarantees: A Risk-Controlled, Transport-Aware Early-Warning System for Dust Episodes in Saudi Arabia and the Gulf'
d=doc()
for l in ['Khaled M. Alhawiti','Department of Computer Science, Faculty of Computers and Information Systems','University of Tabuk, Tabuk 47313, Saudi Arabia','Email: khalhawiti@ut.edu.sa','','6 December 2026','','The Editor-in-Chief','Systems (MDPI)','','Subject: Submission of a Research Article','','Dear Editor,']: d.add_paragraph(l)
body=[f'I am pleased to submit the manuscript entitled "{TITLE}" for consideration as a Research Article in Systems.',
'Dust episodes dominate particulate exposure across the Arabian Peninsula, and operational forecasts such as those of the Copernicus Atmosphere Monitoring Service are available days ahead. Yet a forecast becomes useful only when it is turned into a warning, and existing approaches give no statement of how often such a warning will miss an episode. The manuscript treats dust early warning as a socio-technical system. It combines a transport-aware correction of CAMS forecasts, using wind-aligned upstream dust-flux features, with Conformal Risk Control, which sets the warning threshold so that the expected share of missed dust days stays below a level chosen by the operator.',
'Using open data for 23 airports in Saudi Arabia and the Gulf, the guarantee held in an independent 2026 test year: realised miss rates were 0.041, 0.062 and 0.169 for targets of 0.05, 0.10 and 0.20. The study also reports the price of each guarantee in false alarms, about 172 false-alarm days per airport-year for a 10% miss limit, one-third fewer than calibrated CAMS required, and the relative economic value for users with different cost–loss ratios. These results show that the reliability of a warning system, its cost and the users who benefit can be specified before deployment, which places the work within the journal\'s scope in systems engineering, decision theory, socio-technical systems and artificial intelligence.',
'The work builds on my earlier article in Systems (2026, 14, 320; doi:10.3390/systems14030320), which is cited in the manuscript. The research question, target, physics, data, methods and text of the present manuscript are new, and no text, data or results are reused. A separate manuscript on the Riyadh Metro and urban nitrogen dioxide, which shares some open data infrastructure but addresses a different question with different methods, has been prepared for another journal. This manuscript has not been submitted previously to any MDPI journal.',
'I confirm that this manuscript is original, has not been published previously and is not under consideration for publication elsewhere. As the sole author, I have approved the submission. This research received no external funding, and I have no conflicts of interest to declare. Generative AI (Claude, Anthropic) was used to assist with writing analysis code, drafting text and checking references, as disclosed in the Methods and Acknowledgments; I reviewed and verified all content and take full responsibility for it. All data are openly available, and the code is available at https://github.com/alhawiti79/dust-ews-systems.',
'Thank you for considering this manuscript.','','Sincerely,','','Khaled M. Alhawiti']
for b in body: d.add_paragraph(b)
d.save(H/'Cover_Letter_Systems.docx')
d=doc(); d.add_heading('Suggested reviewers (enter in the MDPI submission system, not in the cover letter)',2)
R=[('Prof. Ashraf Farahat','Department of Physics, King Fahd University of Petroleum & Minerals (KFUPM), Dhahran, Saudi Arabia','ashraf.farahat@kfupm.edu.sa','+966-13-860-7290','https://physics.kfupm.edu.sa/People/faculty/faculty-details/dr.-ashraf-mohamed-samir-farahat','Dust storms, aerosol remote sensing and their effects over Saudi Arabia.'),
   ('Dr. Diana Francis','Associate Professor, Department of Earth Science, Khalifa University, Abu Dhabi, United Arab Emirates','diana.francis@ku.ac.ae','+971 2 312 3333 (university switchboard)','https://www.ku.ac.ae/college-people/dr-diana-francis','Dust storms, aerosols and air quality in the Middle East and the UAE.'),
   ('Prof. Stephen Bates','Assistant Professor, Department of Electrical Engineering and Computer Science, Massachusetts Institute of Technology, Cambridge, MA, USA','s_bates@mit.edu','not listed','https://stephenbates19.github.io/','Conformal prediction and Conformal Risk Control (references 10 and 13 of the manuscript).')]
for n,a,e,ph,w,why in R:
    d.add_paragraph(n).runs[0].bold=True
    for k,v in (('Affiliation',a),('Email',e),('Phone',ph),('Homepage',w),('Expertise',why)): d.add_paragraph(f'{k}: {v}')
d.add_paragraph('Contact details were taken from each reviewer\'s public institutional page on 6 December 2026. None of them is a collaborator or co-author of the author.')
d.save(H/'Suggested_Reviewers_Systems.docx')
d=doc(); d.add_heading('Highlights',2)
for l in ['How does this work relate to systems science?','• It treats dust early warning as a socio-technical system whose reliability, cost in false alarms and value to different users are set by design.','• It shows that guarantee levels for different user groups, rather than one public threshold, are a governance choice for city warning systems.','What are the main findings and implications?','• Conformal Risk Control kept the miss rate of dust-day warnings within the chosen limit at 23 Saudi and Gulf airports in an independent test year.','• A 10% miss-rate guarantee cost about 172 false-alarm days per airport-year, one-third fewer than calibrated CAMS forecasts required.']: d.add_paragraph(l)
d.save(H/'Highlights_Systems.docx')
for i,f in enumerate(['fig_guarantee.png','fig_rev.png','fig_loso.png'],1): shutil.copy(H.parent/'figures'/f,H/f'Figure{i}.png')
print('ok')
