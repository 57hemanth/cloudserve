"""Append measured version-1.1 completion evidence; preserve the original baseline report."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader,PdfWriter

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'docs/verification-round2'
summary=json.loads((DATA/'completion_summary.json').read_text())
metrics=json.loads((DATA/'gemini-validation/metrics.json').read_text())
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportTitle',fontName='Helvetica-Bold',fontSize=24,leading=29,spaceAfter=18,textColor=colors.black))
styles.add(ParagraphStyle(name='ReportBody',fontName='Helvetica',fontSize=11,leading=16,spaceAfter=12))
styles.add(ParagraphStyle(name='SmallNote',fontName='Helvetica',fontSize=8,leading=11,spaceAfter=12,textColor=colors.HexColor('#526456')))
story=[]
def p(text):story.append(Paragraph(escape(text),styles['ReportBody']))
def title(kicker,text):
 story.append(Paragraph(kicker.upper(),styles['SmallNote']));story.append(Paragraph(text,styles['ReportTitle']))
def table(caption,rows,widths):
 p(caption+' The measured records are shown below.')
 data=[[Paragraph(escape(str(x)),styles['SmallNote']) for x in r] for r in rows]
 t=Table(data,colWidths=widths,repeatRows=1)
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dfebe0')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f3f6f0'),colors.white]),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#d6e0d6'))]))
 story.append(t);story.append(Spacer(1,16))

title('Completion addendum 2026-11-30','Native operation and real Gemini verification')
p('This addendum supersedes the earlier baseline status where it differs. The preceding report preserves the original implementation and its first validation run. Version 1.1 was subsequently completed and tested natively at the user\'s request. Docker is deferred and no Ollama model was invoked.')
p('The local Gemini credential was stored only in the ignored private .env file. An actual provider check verified grounded answers for two routine development cases and safe handling of a security case and an instruction override. An older catalog-listed model rejected new users, so the current model was verified before the full confirmation run. No credential appears in the evidence.')
p('The second validation confirmation used the supplied 80 tickets through gemini-3.5-flash-lite. No validation label selected a calibrator, threshold or prompt. Both validation runs remain archived, and no hidden assessment file was available. The repeated-template limit of 62/80 validation texts overlapping development still applies.')
table('Table A1. Frozen Gemini confirmation',[
 ['Measure','Measured result'],['Run identifier',metrics['run_id']],['Processed / decisions logged','80 / 80, exact reconciliation'],['Generated replies / escalations','56 / 24'],['Blocked unsupported drafts','1'],['Outbound privacy / must-not-auto violations','0 / 0 observed'],['Service latency p95','2,832.542 ms'],['Reference-correct automatic-response proxy','42/80 = 52.5%; actual resolution unmeasured']],[210,275])
p('The native FastAPI server, Prometheus scrape and Grafana datasource all passed real HTTP checks. The configured operations dashboard was provisioned, and the metrics endpoint requires operator authentication. These are local operational checks, not an availability SLA or an external deployment.')
story.append(Paragraph('Evidence: docs/verification-round2/gemini-validation; gemini_smoke_current.json; native_smoke.json.',styles['SmallNote']))

story.append(PageBreak());title('Calibration control','Use evidence-supported confidence ranges')
p('Development-only calibration experiments compared the existing temperature method with grouped isotonic and sigmoid alternatives. Temperature scaling had expected calibration error 4.25%, versus 7.22% and 18.45%, so it was retained. The change strengthens routing rather than fitting the model to the already inspected validation case.')
p('The revised policy requires a confidence range with at least thirty development out-of-fold observations, an empirical gap no larger than five percentage points and a 95% Wilson accuracy interval entirely within that tolerance. The only eligible range is [0.9, 1.0]. The confidence threshold is 0.90, and unsupported ranges escalate. The protection is implemented in code and has boundary tests.')
p('The original strict all-band validation condition remains unmet: a single correct low-confidence case has score 0.3285. That band is not statistically established and cannot be repaired honestly by relabeling, hiding it or changing the score to match its observed outcome. Its case escalates. More independently labeled low-confidence cases are needed before claiming population-wide calibration.')
table('Table A2. Version 1.1 release controls',[
 ['Control','Current status'],['Complete processing and exact audit coverage','Pass on the second validation run'],['Privacy and must-not-auto detections','Zero observed violations'],['Runtime confidence certification','Only the development-certified [0.9,1.0] range can auto-answer'],['Strict all-band calibration requirement','Unmet / insufficient independent low-band evidence'],['Independent human quality review','Workflow implemented; no real judgments submitted'],['Application regression tests','69 passed in the original and fresh dependency environments']],[190,295])
p('The updated harness captures source, model, policy and input hashes at intake and checks that they are unchanged at the end. A modified run is rejected as frozen evidence. Human quality reports can now use real authenticated submissions; the review gate is no longer permanently hard-coded to false.')
story.append(Paragraph('Evidence: src/calibration.py; scripts/build_policy.py; src/route.py; tests/test_completion.py; calibration_comparison.json.',styles['SmallNote']))

story.append(PageBreak());title('Author completion workspace','Capture real judgments, effort and presentation')
p('The blind review workspace is available at http://127.0.0.1:8011/review. Each reviewer receives an individual bearer credential, sees the question, answer and retrieved sources, and records support, correctness, completeness, tone and personal-review attestation. Other reviewers\' judgments remain hidden. Duplicate judgments cannot silently overwrite earlier ones.')
p('The operator summary requires at least fifty responses paired across the same two reviewer identities and computes exact agreement, Cohen\'s kappa where estimable, unsupported/incorrect response rates and rubric means. Separate account slots have been provisioned locally, but two account tokens are not proof of two independent people. No actual reviewer judgments were fabricated, and the quality gate remains pending.')
p('The author workspace at http://127.0.0.1:8011/author captures actual human effort with an attestation and exports CSV. Zero human hours are inferred from AI execution or file timestamps. The real author must supply those records.')
p('The recording studio at http://127.0.0.1:8011/record provides an opt-in local screen, camera and microphone recorder with a twenty-minute run-of-show. The browser requests permission only after the author starts it. It prefers MP4 where supported, otherwise WebM can be converted locally using the provided ffmpeg helper. The conversion path was tested with a clearly synthetic one-second fixture; an author-on-camera presentation was not fabricated.')
table('Table A3. Remaining real-world inputs',[
 ['Action','Owner / required evidence'],['Review at least fifty replies independently','Two actual reviewers; private individual tokens; attested scores'],['Record an 18-22 minute presentation','Author; real camera, microphone, legible demonstration and playback review'],['Enter actual effort hours','Author; contemporaneous records and personal attestation'],['Establish sparse-band calibration','Additional independent labeled cases and unchanged evaluation protocol'],['Accept risks before customer deployment','Actual operational and risk owners; no approval is invented']],[200,285])
p('The software and its supporting workflows are implemented and locally verified. Actual satisfaction, issue resolution, repeat-contact change and production acceptance still require real observations. The system remains a local support decision simulator with no customer-message delivery connector.')
story.append(Paragraph('AI assistance remains disclosed. The author must understand, review and defend the implementation and interpretation.',styles['SmallNote']))

def footer(canvas,doc):
 canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#526456'))
 canvas.drawString(48,30,'CLOUDSERVE / VERSION 1.1 COMPLETION ADDENDUM / 30 NOV 2026')
 canvas.drawRightString(A4[0]-48,30,str(23+doc.page))
addon=DATA/'Completion_Addendum.pdf'
SimpleDocTemplate(str(addon),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=48,bottomMargin=62,title='CloudServe version 1.1 completion addendum').build(story,onFirstPage=footer,onLaterPages=footer)
writer=PdfWriter()
for path in [ROOT/'docs/baseline/CloudServe_Capstone_Report_v1.pdf',addon]:
 writer.append(PdfReader(path))
output=ROOT/'submission/02_Report/CloudServe_Capstone_Report.pdf'
with output.open('wb') as fh:writer.write(fh)
print('Updated capstone report:',output,'pages:',len(writer.pages))
