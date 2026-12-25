#!/usr/bin/env python3
"""Build data/cases.json (judicial history) from sources/court, sources/aim2 and sources/iudc.
The table below was filled in by reading the decisions. Date basis:
  stated  printed on the decision, or given by another court document or an official note
  file    the decision has no date; this is when its file was made
  after   the decision has no date; this is the last date it mentions, so it was decided then or later
  month   only the month is known
  year    only the year is known"""
import glob,hashlib,html,json,os,re,subprocess,sys,concurrent.futures as cf
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,'tools')
from docx_text import conv
A='sources/court/Archived/Archived/'; B='sources/court/2026-27/2026-27/'; E='sources/aim2/'
S='Student Body Supreme Court'; P='Three-justice panel'; X='Election Commission'; D='Election Director'
C=[]
def case(id,cap,body,filed,decided,basis,disp,note,docs,status=None,by=None,law=None): C.append(dict(id=id,caption=cap,body=body,filed=filed,decided=decided,basis=basis,by=by,disposition=disp,note=note,docs=docs,status=status,law=law))
def sp(y,t,n): return f'{A}{y}/{t}/SBSC-{n}/'
EL='Election Cases'; OA='Other Appeals'
# Rulings before the docket numbers begin, and two later ones that have no number on file. "SC-" labels are ours, not the Court's.
# A document given as path#start#end is the part of that file between the two phrases.
IT='sources/iudc/items/'; N8=sp('2007-08',OA,'2008-05')+'*.docx'; M='mention'; IAU={x['name']:f"https://web.archive.org/web/{x['ts']}/{x['url']}" for x in json.load(open('sources/ia/list.json'))}; WB='sources/wayback-court/'   # the Court's old website, from the Internet Archive
case('SC-1993','1993 IUSA election dispute',S,None,'1993-04-15','after','New campus-wide election ordered for April 26, 1993','The Court threw out the election of March 30. A bill to carry out the ruling failed in the Senate on April 15. The written majority opinion has not been found.',[('Resolution 93-4-10, quoting the ruling',IT+'6108vx75b/*.txt')],M)
case('SC-1994','Bylaw interpretation: off-campus Senate candidates',S,None,'1994','year','Candidates need not already live in the district','The Court followed this ruling in 1995 (SC-1995), and that is all that is known of it.',[('Senate minutes, March 2, 1995',IT+'3n204j40k/*.txt#Regardless, we made#That is our decision.')],M)
case('SC-1995','Bylaw interpretation: residence hall candidates (Stone)',S,None,'1995-02-16','after','A student may run for a seat in another residence hall, 5-0','A signed, notarized letter of intent is needed. The justice reporting this said the Court had made three interpretations that year; the other two have not been found.',[('Senate minutes, March 2, 1995',IT+'3n204j40k/*.txt#Regardless, we made#That is our decision.'),('Congress minutes, February 16, 1995',IT+'wh247b58c/*.txt#Faulkner: Supreme Court report.#signed by that time.')],M)
case('SC-1996','Resolutions 96-2-4 and 96-2-5 (constitutional referendum)',S,None,'1996-07-15','stated','Referendum results unconstitutional; unanimous','Most ballots had been thrown out, and voters were not given the text. The vote would have merged the two houses. Two weeks later the Court ruled on what this meant for the bylaws (SC-1996-2).',[('Opinion (reprinted in SBSC-2008-05)',N8+'#07/15/96 - RESOLUTIONS#concur with Guthrie.'),('Congress minutes, August 1, 1996',IT+'dv140c622/*.txt#now into the really complex#I did a little better.')])
case('SC-1996-2','Resolutions 96-2-20, 95-11-11 and 93-10-2 (which bylaws apply)',S,None,'1996-07-29','stated','Bylaws returned to Resolution 93-10-2, with two clauses of 95-11-11','Follows from the ruling of July 15: bylaws written for a merged Congress could not apply until students approved the merger. SC-1997 overturned part of this order.',[('Opinion',WB+'20010421190714-072996-1.html')])
case('SC-1997-2','1997 Elections Code contestments (OCBY)',S,'1997-03-31','1997-04-04','after','Violations upheld; fines cut from $200 to $150','The Elections Commission had fined the OCBY ticket for litter and for chalking under bus shelters. The Court wrote two opinions on the same fines. Its page is headed March 31, 1997, but one opinion mentions April 4.',[('Decision on contestment 2',WB+'20010421195242-033197-2.html'),('Decision on contestment 1',WB+'20010421195527-033197-1.html')])
case('SC-1997','Bylaws hearing: which bylaws are in force',S,None,'1997-09-29','stated','Bylaws of Resolution 95-11-11 in force; 1996 order overturned in part','Lists which bylaw amendments of 1996 and 1997 stand. It removed one clause of 96-2-3 and held 96-10-16 invalid.',[('Dissent of Justice Miller',WB+'20010421215211-092997-2.html'),('Opinion (reprinted in SBSC-2008-05)',N8+'#09/29/97 - BYLAWS HEARING#final decision on this matter')])
case('SC-1998-1','1998 IUSA election dispute',S,None,'1998-04-13','stated','Election overturned for voter fraud; new election ordered','The Court also suggested that the Residence Halls Association Judicial Board help run the new election. The opinion has not been found.',[('Resolution 98-4-8',IT+'sf268r78j/*.txt'),('Resolution 98-4-9',IT+'@98-4-9/*.txt'),('Resolution 98-4-5',IT+'m613nh07v/*.txt')],M)
case('SC-1998-2','Appendix E, Part III (student organization funding)',S,None,'1998','year','Held unconstitutional, 5-0','Decided by August 1998, when Resolution 98-8-3 called it recent. The opinion has not been found.',[('Resolution 99-1-11',IT+'c821h5236/*.txt'),('Resolution 98-8-3',IT+'xk81k705t/*.txt')],M,law='1998-08-31')
case('SC-1999','Opinion on Section 308',S,None,'1999-01-21','after','Result not recorded','The minutes only say that the Court reported an opinion.',[('Congress minutes, January 21, 1999',IT+'4j03dj486/*.txt')],M)
case('SC-2001','Resolution 00-11-06 (Chief Justice as Elections Coordinator)',S,None,'2001-01-17','stated','Held unconstitutional','No one had filed a challenge, which led Congress to propose limits on the Court. The opinion has not been found; a brief against it is reprinted in SBSC-2008-05.',[('Brief of an election commissioner, January 22, 2001',N8+'#2001 Amicus Curiae Brief by Mr. Paul Musgrave#Appendices to 2001 Amicus Curiae Brief'),('Congress minutes, January 25, 2001',IT+'b5645998z/*.txt'),('Congress minutes, February 13, 2001',IT+'hd76sk14q/*.txt')],M)
case('SC-2010','Petition against the IUSA Funding Board (Gillard)',S,'2010-03-28','2010-03-31','stated','Withdrawn before a ruling','The petition said that a restructuring of the Funding Board broke the bylaws. The petitioners withdrew it after learning that a key fact was wrong: the Dean of Students, not the Board of Trustees, had handed the fund to IUSA.',[('Petition',WB+'20100628095957-*.docx'),('Withdrawal',WB+'20100702190844-*.pdf!')],'final')
case('SC-2016','RISE for IUSA and REAL for IUSA v. Election Commission',S,None,'2016-04','month','Election Commission affirmed; REAL kept its win','RISE wanted REAL disqualified over the voting link; REAL wanted its lost votes back. The Court left the 21.4 percent deduction in place. Known only from news reports.',[],M)
case('SBSC-2002-01','Steel Election Ticket v. Kirkwood Election Ticket',S,None,'2002','year','E-mail fine raised from 9% to 32%; intimidation penalty struck down','The Court counted four e-mail violations by Kirkwood instead of one and added up the fines. It found no reckless voter intimidation. One justice dissented in part. The decision has no date and no docket number; the Court’s website lists it as SBSC-02-01.',[('Writ of certiorari',sp('2001-02',EL,'2002-01')+'cert2002.docx'),('Decision',WB+'20051029070858-*.pdf')])
case('SBSC-2002-02','Willke v. IUSA Congress',S,None,'2002','year','Members must belong to the group they represent; Congress decides removals','A petition questioned the seats of thirteen members of Congress. The Court read Art. II, § 1 to require membership from the first fall meeting to the end of the term, and Art. II, § 7(b) to govern removal. Three justices dissented in part. The decision is printed with docket 02-01; the Court’s website lists it as SBSC-02-02.',[('Decision',WB+'20051029070812-*.pdf')])
case('SBSC-2003-01','Action Election Ticket v. Crimson and Unity Election Tickets',S,None,'2003-03-26','file','Election Commission affirmed','The Commission acted within its authority in rejecting Action’s complaint. Some justices dissented.',[('Writ of certiorari',sp('2002-03',EL,'2003-01')+'cert2003.docx'),('Elections Commission’s decision',WB+'20030806200558-*.pdf'),('Crimson reply brief',WB+'20030914182033-*.pdf'),('Decision',sp('2002-03',EL,'2003-01')+'Action*.docx')])
case('EC-2003-1','Wilkie Residents Association v. Crimson Election Ticket',X,None,'2003-03-10','stated','Violation found; 5% fine','The Commission found that Crimson broke the rules of Wilkie residence hall. Campaigning near students’ own computers did not count as campaigning at a polling place. The number is ours.',[('Decision',WB+'20030914182007-*.pdf')])
case('SBSC-2004-02','Crimson and Fusion Election Tickets v. Big Red Election Ticket',S,None,'2004-03-11','file','Election Commission affirmed','Upheld the disqualification of Big Red’s executive candidates for reporting only half of a shirt order. The writ is printed with docket SBSC-04-01, the decision with SBSC-04-02.',[('Writ of certiorari',sp('2003-04',EL,'2004-02')+'cert2004.docx'),('Decision',sp('2003-04',EL,'2004-02')+'crimson*.docx')])
case('SBSC-2005-01','In re Petition for Temporary Restraining Order Against Chastain (Merriweather)',S,None,'2005-01-27','stated','Denied','No jurisdiction over a former employee’s contract claim against the student body president.',[('Decision',sp('2004-05',OA,'2005-01')+'*.docx')])
case('EC-2005-1','Advisory opinions 05-01, 05-02 and 05-03',X,None,'2005-02-07','file','Painting the Jordan Avenue bridges allowed; print quota not an expense','Three answers from the Elections Commission: painting over a rival’s message on the bridges is allowed by custom, candidates need not report the value of their own work on a website, and use of the print quota need not be reported. The number of this entry is ours.',[('Opinion 05-03, print quota',WB+'20050522163531-*.pdf'),('Opinion 05-02, websites',WB+'20050522165156-*.pdf'),('Opinion 05-01, bridge painting',WB+'20050522171938-*.pdf')])
case('SBSC-2005-02','Kirkwood Election Ticket v. Vote for Pedro Election Ticket',S,'2005-03-02','2005-03-04','stated','Certiorari denied','Kirkwood’s request for a run-off election was filed after the deadline. The Court also ordered Congress to release requested documents.',[('Complaint to the Elections Commission',WB+'20051029070815-*.pdf'),('Elections Commission’s decision',WB+'20051029070803-*.pdf'),('Petition for certiorari',WB+'20051029070756-*.pdf'),('Motion for discovery',WB+'20050404062703-*.pdf'),('Denial of certiorari',sp('2004-05',EL,'2005-02')+'*.docx')])
case('SBSC-2008-01','Big Red v. Adam Pozza and the Kirkwood Ticket',S,'2008-03-28','2008-04-06','file','Kirkwood’s petition denied; Big Red’s granted and remanded','Cross-appeals over campaign e-mails sent by a Kirkwood supporter.',[('Decision',sp('2007-08',EL,'2008-01')+'*.docx')])
case('SBSC-2008-02','Big Red Elections Ticket v. Kirkwood Elections Ticket (writ)',S,None,'2008-04-19','file','Review granted; decided as SBSC-2008-03','The Commission had kept no record of its hearing, so the Court agreed to hear the evidence again.',[('Writ of certiorari',WB+'20080613180153-*.pdf')])
case('SBSC-2008-03','Big Red Elections Ticket v. Kirkwood Elections Ticket',S,None,'2008-04-22','file','Commission’s decision vacated; Kirkwood disqualified','The Commission misapplied the Elections Code and its evidence standard. One justice concurred in part and dissented in part.',[('Addendum to the decision, April 28, 2008',WB+'20080613180140-*.pdf'),('Decision',sp('2007-08',EL,'2008-03')+'*.docx')])
case('SBSC-2008-04','In re Petitions Challenging the IUSA Elections Code (writ)',S,None,'2008-04-24','file','Review granted; decided as SBSC-2008-05','Two students challenged §§ 802, 907 and 1104 of the Elections Code. The Court noted that no record shows Congress ratified the 2007 version of the code.',[('Writ of certiorari',WB+'20080613180212-*.pdf')])
case('SBSC-2008-05','In re Petitions Challenging the IUSA Elections Code',S,None,'2008-05-02','file','Elections Code §§ 802, 907 and 1104 held unconstitutional','The sections took election disputes away from the Court, against Art. IV, § 2. The file also reprints IUSA Supreme Court rulings from 1996, 1997 and 2001.',[('Decision',sp('2007-08',OA,'2008-05')+'*.docx')])
case('SBSC-2009-01','Btown Ticket v. Elections Commission',S,'2009-03-27','2009-03-29','file','Reversed and remanded','Btown was fined without a chance to respond, which denied it due process.',[('Decision',sp('2008-09',EL,'2009-01')+'*.docx')])
case('SBSC-2010-01','iUnity v. IUSA Elections Commission and Kirkwood',S,'2010-03-02','2010-03-06','file','Injunction granted','The Commission could not strike Election Code § 303.1; the last properly approved polling places stood for 2010.',[('Kirkwood brief',WB+'20100310201639-*.pdf'),('Elections Commission reply brief',WB+'20100310201741-*.pdf!'),('Amicus brief of Fields',WB+'20100310201719-*.pdf'),('Decision',sp('2009-10',EL,'2010-01')+'*.docx')])
case('SBSC-2010-02','iUnity v. IUSA Elections Commission',S,'2010-03-02','2010-03-07','file','Dismissed without prejudice','No evidence was offered that a commissioner had acted with bias.',[('Decision',sp('2009-10',EL,'2010-02')+'*.docx')])
case('SBSC-2011-01','Ex parte Miller, Caudill, and Kellogg',S,'2011-02-18','2011-02-24','file','Petition withdrawn','The Court accepted the withdrawal without ruling on the merits.',[('Order',sp('2010-11',OA,'2011-01')+'*.docx')])
case('SBSC-2011-02','In re Petition for Injunctive Relief Against Neil Kelty',S,'2011-02-24','2011-02-27','stated','Preliminary injunction granted; lifted March 10, 2011','Two petitions said that Kelty’s firm was paid by IUSA while Kelty worked for it. The Court stopped payments to the firm until a full hearing. The petitioners withdrew before that hearing (SBSC-2011-03).',[('Order granting review',WB+'20110310211546-*.pdf'),('Motion to dismiss',WB+'20110810213937-*.pdf'),('Ruling on the injunction',WB+'20110310211531-*.pdf')])
case('SBSC-2011-03','Kelty v. Kingsolver and Winget',S,None,'2011-03-10','stated','Petition withdrawn; injunction lifted','The petitioners withdrew after Congress voted against impeaching Kelty on March 8. The Court did not rule on the claims.',[('Order',WB+'20110810213940-*.pdf')])
case('SBSC-2013-02','SPARC v. IUSA Election Commission',S,'2013-03-21','2013-04-01','file','Election Commission reversed','A ticket is not disqualified because one of its candidates withdraws.',[('Opinion',sp('2012-13',EL,'2013-02')+'*.docx')])
case('SBSC-2015-04','Amplify for IUSA v. IUSA Election Commission',S,'2015-04-14','2015-04-23','after','Election Commission affirmed','Upheld Amplify’s disqualification for breaking the campaign finance rules. The ticket had left free T-shirts and a miniature pony out of its financial statement. Some justices dissented; most joined a part criticising how advisory opinions were issued.',[('Election Commission’s decision','sources/ia/files/ec-amplify-decision.pdf'),('Writ of certiorari',sp('2014-15',EL,'2015-04')+'amplify-ec*.docx'),('Opinion',sp('2014-15',EL,'2015-04')+'amplify-decision.docx')])
case('SBSC-2017-01','Engage with IUSA v. Election Commission',S,None,'2017-03-31','after','Certiorari denied; Commission affirmed','No clear error in giving Empower IU a 0% penalty.',[('Denial of certiorari',sp('2016-17',EL,'2017-01')+'*.docx')])
case('SBSC-2017-03','Engage with IUSA v. Election Commission',S,None,'2017-03-31','after','Certiorari denied; Commission affirmed','A second appeal by Engage from the Commission’s March 31 decisions.',[('Denial of certiorari',sp('2016-17',EL,'2017-03')+'*.docx')])
case('SBSC-2017-04','Focus for IUSA v. Election Commission',S,'2017-04-02','2017-04-02','after','Certiorari denied; Commission affirmed','The appeal came a day after the deadline.',[('Denial of certiorari',sp('2016-17',EL,'2017-04')+'*.docx')])
case('SBSC-2018-01','Reform v. IUSA Election Commission',S,None,'2018-04-02','after','Election Commission overruled','The Commission should have deducted 5% of votes for missing e-mails, and its 10% deduction for missing receipts was too high.',[('Preliminary decision',sp('2017-18',EL,'2018-01')+'*.docx')])
case('SBSC-2018-02','Voice v. IUSA Election Commission',S,None,'2018','year','Election Commission upheld','An election cycle ends with the election, so a candidate disqualified in 2017-18 could be appointed for 2018-19.',[('Preliminary decision',sp('2017-18',EL,'2018-02')+'*.docx')])
case('SBSC-2018-03','Voice IUSA v. IUSA Election Commission',S,None,'2018-04-03','after','Certiorari denied; Commission affirmed','The Commission properly declined to penalise Reform for its complaint.',[('Denial of certiorari',sp('2017-18',EL,'2018-03')+'*.docx')])
case('SBSC-2018-04','Voice IUSA v. IUSA Election Commission',S,None,'2018-04-03','after','Election Commission overruled','Reversed the Commission’s vote deduction against Voice over when its financial statements were filed.',[('Decision',sp('2017-18',EL,'2018-04')+'*.docx')])
case('SBSC-2018-11','Matthews v. VOICE Executive Party',S,'2018-10-12','2018-11-07','stated','For VOICE','The executive had not unconstitutionally withheld its budget. Congress alone has the power to generate and pass one.',[('Opinion',A+'2018-2019/Appeals/*.pdf')])
case('SBSC-2020-01','Defy v. Inspire',S,None,'2020-04-23','stated','Remanded to the Election Commission','Clear error in dismissing a complaint about a mass e-mail as out of time. We removed the names of high school students from the petition.',[('Petition','sources/iustug/files/doc__Request-for-Review1.pdf'),('Opinion',A+'2020-2021/Appeals/*.pdf')])
E1='2020-21/Election Cases/SBSC-2021-'
case('SBSC-2021-01','Inspire IUSG v. IUSG Election Commission',S,None,'2021','year','Certiorari denied','The Court may only hear a dispute after a formal complaint. Decided before SBSC-2021-03, which cites it.',[('Denial of certiorari',A+E1+'01/*.docx')],None,None,'2021-04-06')
case('SBSC-2021-02','Inspire IUSG v. IUSG Election Commission (Inspire I)',S,None,'2021-04-20','after','Vacated and remanded','Complaints 1 and 2 were properly filed, but Inspire had been denied due process.',[('Opinion',A+'2020-2021/Election Complaints/Inspire 01/*.pdf')],None,'2021-04-24')
case('SBSC-2021-03','Ireland v. IUSG Election Commission',S,None,'2021','year','Election Commission affirmed','The Commission’s dismissal of a complaint against Elevate stands.',[('Opinion',A+"2020-2021/Election Complaints/Ireland*.pdf")],None,None,'2021-04-20')
case('SBSC-2021-04','Inspire IUSG v. IUSG Election Commission',S,'2021-04-08','2021-04-09','after','Certiorari denied','Ten consolidated petitions. Six were late and none gained enough votes.',[('Denial of certiorari',A+E1+'04/*.docx')])
case('SBSC-2021-05','Inspire IUSG v. IUSG Election Commission (Inspire II)',S,'2021-04-15','2021-04-28','stated','Affirmed in part, reversed in part','Penalty upheld for a newspaper interview, reversed for text messages. Certiorari was granted on April 15. Both dates come from Inspire’s later petition.',[('Certiorari order',A+'2020-2021/Election Complaints/Inspire 02/*Cert*.pdf'),('Opinion',A+'2020-2021/Election Complaints/Inspire 02/Inspire II 2021.pdf')])
case('SBSC-2021-06','Inspire IUSG v. IUSG Election Commission (Inspire III)',S,None,'2021-04-24','after','Certiorari denied','The Court rejected all five claims, including bias by commissioners.',[('Denial of certiorari',A+'2020-2021/Election Complaints/Inspire 03/*.pdf')])
case('SBSC-2021-07','In re Inspire for IUSG',S,'2021-05-11','2021-05-11','after','Denied, then granted in part the same day','The Chief Justice issued a denial; a majority then issued its own order granting review of how the election was certified. The final ruling is not in the files.',[('Petition',A+E1+'07/INSPIRE*.docx'),('Denial (Chief Justice)',A+E1+'07/In re*.docx'),('Order granting in part',A+E1+'07/Inspire v*.docx')],'missing')
case('SBSC-2021-08','In re CECR1',S,None,'2021-09-24','after','Ratification affirmed','The student body’s vote made the challenge to the amendment moot. The date is the referendum’s.',[('Decision',A+'2021-22/Other Appeals/SBSC-2021-08/*.docx')])
case('SBSC-2021-09','Syed v. Jackson',S,None,'2021','year','Violation found in part','Spending outside the budget passed by Congress broke Art. II, § 3. Spending by officials awaiting confirmation did not. Decided after August 5, 2021.',[('Opinion',A+'2021-22/Other Appeals/SBSC-2021-09/*.docx')],None,None,'2021-08-05')
case('SBSC-2022-01','Wolak v. IUSG Election Commission',S,'2022-09-27','2022-09-27','after','Election Commission reversed','The Commission could not extend the 72-hour deadline for financial statements. Six candidates’ elections were voided. IU’s archive files this decision twice, once under the title of the petition, which is missing.',[('Decision',A+'2022-23/Election Cases/SBSC-2022-01/*.docx')])
case('SBSC-2023-01','In re IUSG Account Expenditures (Chism)',S,'2023-02-26','2023-02-26','after','Declaratory relief granted','Spending from any IUSG account needs an appropriation by Congress. The filing date is approximate.',[('Petition',A+'2022-23/Other Appeals/SBSC-2023-01/Writ*.docx'),('Order',A+'2022-23/Other Appeals/SBSC-2023-01/SBSC*.docx')])
case('SBSC-2023-02','D.A.R.E. v. IUSG Election Commission (Griffin)',S,None,'2023-03-08','after','Review granted','Appeal over alleged violations by the IGNITE ticket. The final ruling is not in the files.',[('Petition',E+'Judiciary_2023/DARE_v._Election_Commission_Petition*/*.pdf'),('Order granting review',E+'Judiciary_2023/2023-02_Grant*/*.pdf')],'missing')
case('SBSC-2024-01','In re Oversight Committee Investigation of the Ignite Administration',S,'2024-01-05','2024-01-05','after','Certiorari denied','Only one justice’s dissent survives; the outcome is taken from it.',[('Dissent',A+'2023-24/McDowell*.docx')],'missing')
case('SBSC-2024-02','Wolak v. IUSG Election Commission and Ignite',S,'2023-12-11','2024-01-14','after','Relief denied','A late financial statement did not undo an election already certified.',[('Order accepting the appeal',A+'2023-24/Ignite*.docx'),('Final decision',A+'2023-24/Final*.docx')])
case('SBSC-2024-03','UNITED v. Election Commission',S,'2024-04-05','2024-04-05','after','Election Commission affirmed; UNITED disqualified','The Court counted GroupMe messages as text messages and upheld the 20 penalty points, more than enough to disqualify UNITED. It had earlier refused an injunction. The outcome comes from news reports; the final ruling is not in the files.',[('Writ of certiorari',A+'2023-24/UNITED*.docx')],'missing')
Q=A+'2024-25/Appeals/'; Z=Q+'SBSC-2024-04/'
case('SBSC-2024-04','Cavinder v. IUSG Student Body Congress',S,'2024-11-20','2025-01-09','stated','CEA 1024 held unconstitutional','At-large seats conflict with Art. II, §§ 1 and 4, so the Court struck down R.B. § 3-5-4.6. The date is from the note printed in the Bylaws. A hearing was held on January 5, 2025.',[('Petition',Z+'1*/*.docx'),('Writ of certiorari and injunction',Z+'2*/*.docx'),('Reply brief',Z+'3*/*.docx'),('Amicus brief (Tyndall)',Z+'4*/Amicus*.docx'),('Appellant’s oral argument',Z+'5*/*oral argument*.pdf'),('Final opinion',Z+'6*/*.pdf')])
case('SBSC-2025-01','Lane v. IUSG Student Body Congress',S,'2025-03-03','2025-03-06','stated','Injunction granted and widened','Complaints about campaign finance could be filed for 96 hours after voting, because the 24-hour limit in R.B. § 3-9-3 ended before financial statements were due.',[('Petition',Q+'SBSC-2025-01/A*.pdf'),('Reply brief',Q+'SBSC-2025-01/B*.pdf'),('Amicus brief (Thompson)',Q+'SBSC-2025-01/Amicus*/Thompson.pdf'),('Amicus brief (Tyndall)',Q+'SBSC-2025-01/Amicus*/Tyndall*.pdf'),('Decision',Q+'SBSC-2025-01/C*.pdf')])
case('SBSC-2025-02','Cavinder v. Student Body Congress',S,'2025-03-25','2025-03-25','after','Dismissed for lack of jurisdiction','A challenge to how Congress passed bills on March 24, 2025.',[('Petition',Q+'SBSC-2025-02/*petition*.pdf'),('Reply brief',Q+'SBSC-2025-02/*reply*.pdf'),('Final decision',Q+'SBSC-2025-02/*final*.pdf')])
R=B+'Appeals/'
case('SBSC-2026-01','Siddiqi v. Cavinder',S,'2026-10-28','2026-11-06','stated','Certiorari denied','The appeal over a multicultural seat came after the 72-hour limit in R.B. § 6-3-2(c)(1). The Court said the group could reapply. The date is from SBSC-2026-02.',[('Petition',R+'SBSC-2026-01/Petition.pdf'),('Election Director’s decision',R+'SBSC-2026-01/Notif*.pdf'),('Denial of certiorari',R+'SBSC-2026-01/*Denial*.docx')])
case('SBSC-2026-02','Siddiqi v. Syed',S,'2026-12-10','2026-12-17','file','Review granted; case pending','Whether Middle Way House Club qualifies for a multicultural seat.',[('Election Director’s decision',R+'SBSC-2026-02/Multi*.pdf'),('Petition',R+'SBSC-2026-02/Petition.docx'),('Writ of certiorari',R+'SBSC-2026-02/*Writ*.pdf'),('Amicus brief (Cavinder)',R+'SBSC-2026-02/Cavinder*.pdf'),('Background on the multicultural system',R+'SBSC-2026-02/Legis*/Court*.pdf')],'pending')
# election complaints
F=E+'Elections_2019/Complaint_'; G=E+'Elections_2020-2021/Complaint_'
case('EC-SP-2019-01','Vision v. Bridge IU',X,'2019-03-02','2019-03-09','stated','Violation found in part','The name “Bridge IU” was allowed; using the IU trident was not.',[('Complaint',F+'1*/x/*/Complaint 1.pdf'),('First reply brief',F+'1*/x/*/Inital*.pdf'),('Second reply brief',F+'1*/x/*/Second*.docx'),('Ruling',F+'1*/x/*/*Ruling.pdf')])
case('EC-SP-2019-02','Bridge IU v. Vision',X,'2019-03-29','2019-03-29','after','Dismissed','Not enough evidence of stalking or hazing.',[('Complaint (redacted)',F+'2*/x/*/*.pdf!'),('Ruling on complaints 2, 3 and 4',F+'4*/x/*/Election*.pdf')])
case('EC-SP-2019-03','Bridge IU v. Vision',X,'2019-03-29','2019-04-01','stated','No violation','Bringing a dog to a campaign table was not voter fraud.',[('Complaint (redacted)',F+'3*/x/*/Complaint 3 Redacted.pdf!'),('Reply brief (redacted)',F+'3*/x/*/Reply*.pdf!'),('Ruling',F+'3*/x/*/*Ruling.pdf')])
case('EC-SP-2019-04','Bridge IU v. Election Commission',X,'2019-03-29','2019-03-29','after','Dismissed','The ballot printed the ticket as “IU Bridge”, but voters could still recognise it. The complaint names no respondent.',[('Complaint',F+'4*/x/*/Complaint 4.pdf'),('Ruling on complaints 2, 3 and 4',F+'4*/x/*/Election*.pdf')])
case('EC-SP-2020-01','Garcia v. Syed and Aranyi',X,'2020-03-11','2020-03-11','after','Dismissed','Collecting ballot signatures after a Congress meeting was not campaigning. IU’s archive dates this 2021, but the papers are from March 2020.',[('Complaint',G+'1*/x/*/Complaint-Form*.pdf'),('Dismissal',G+'1*/x/*/*Dismissal.pdf')])
case('EC-SP-2020-02','Garcia v. Aranyi and Syed',X,'2020-03-11','2020-03-24','stated','Dismissed','A supporter’s text message was not campaigning by the ticket. The ruling is headed “Complaint Three” but decides Complaint Two.',[('Complaint',G+'2*/x/*/Complaint-Form*.pdf'),('Reply brief',G+'2*/x/*/*Reply*.pdf'),('Ruling',G+'2*/x/*/*Ruling.pdf')])
W=A+'2024-25/Election Complaints/'; RF=W+'Executive/Complaint 09/Reply Brief/Referenced Documents/'
U='sources/iustug/files/'; UE=U+'election-commission__'; UD=U+'doc__'; SITE={x['file'].split('/')[-1]:x['urls'][0].replace('id_/','/') for x in json.load(open('sources/gdrive/jobs-site.json'))}   # IUSG's old website, from the Internet Archive
SITE['election__1-advisory-opinion-spring-2025.pdf']='https://web.archive.org/web/20250525212124/https://iustudentgovernment.indiana.edu//election/1-advisory-opinion-spring-2025.pdf'
case('EC-SP-2020-03','Aranyi and Syed v. Garcia and Hoye',X,'2020-03-12','2020-04-15','stated','Dismissed','Alleged early campaigning at a meeting with the College Democrats. The evidence did not reach the standard needed for a violation. The Court’s folder pairs this complaint with the ruling on Complaint Two.',[('Complaint',RF+'EC-SP-2020-03/*initial*.pdf'),('Reply brief',RF+'EC-SP-2020-03/*reply*.pdf'),('Ruling',UD+'Complaint-Three-Ruling.pdf')])
case('EC-SP-2020-04','Defy v. Inspire',X,'2020-04-09','2020-04-15','stated','Dismissed as late','A complaint about mass campaign e-mails. The Commission first accepted it, then found that it came after the 48-hour limit. We removed the name of a person who only received an e-mail.',[('Complaint',UD+'Complaint-Four.pdf'),('Reply brief',UD+'Reply-Brief-.pdf'),('Ruling',UD+'Complaint-Four-Ruling.pdf')])
case('EC-SP-2020-05/06','Defy v. Inspire',X,'2020-04-18','2020-04-18','stated','Dismissed; the Court then sent it back','Two more complaints about the same e-mails. IU’s privacy office saw no reason to believe that its rules were being broken. On April 23 the Court found clear error in the dismissal (SBSC-2020-01). What the Commission did next was not found. Complaint 6 is left out because it names high school students. We also removed the name of a person who only received an e-mail.',[('Complaint 5',UD+'Complaint-Form-5.pdf'),('Ruling',UD+'Complaint-Five-and-Six-Response-1.pdf')])
_l='The Commission’s own decision was not found; the outcome comes from the Court’s opinion.'
case('EC-SP-2021-01','Leite v. Louden',X,'2021-04-02','2021-04-06','stated','Violation found; vacated on appeal','A mass campaign e-mail. The Commission disqualified the Inspire ticket over this complaint and the next one. The Court vacated both decisions (SBSC-2021-02). '+_l,[('Complaint',UE+'complaint-one-initial.pdf')],'missing')
case('EC-SP-2021-02','Brammer v. Inspire',X,'2021-04-02','2021-04-06','stated','Violation found; vacated on appeal','Campaign text messages sent after a student asked for them to stop. The Court vacated the decision (SBSC-2021-02). '+_l,[('Complaint',UE+'complaint-two-initial.pdf')],'missing')
case('EC-SP-2021-04','Elevate and Legacy v. Inspire',X,'2021-04-04','2021-04-04','after','Violation found in part','Whether reusing the name of the ticket in office made Inspire look like IUSG itself. Inspire got six points for a newspaper interview, which the Court upheld, and six for text messages, which it reversed (SBSC-2021-05). '+_l,[('Complaint',UE+'Complaint-Four-Initial.pdf')],'missing')
case('EC-SP-2021-05','Elevate and Legacy v. Inspire',X,'2021-04-04','2021-04-04','after','No violation found in what it alleged','Mass text messages with no clear way to opt out. The Commission instead found a different violation, which the Court reversed (SBSC-2021-05). '+_l,[('Complaint',UE+'Complaint-Five-Initial.pdf')],'missing')
for _i,_d,_t,_o,_n,_f in(
('FA-2018-01','2018-09-07','No. 1, Fall 2018','A gift card may be used, but its value counts as spending','A candidate asked about paying for pizza with a gift card.','Advisory-Opinion-1_2018.pdf'),
('SP-2019-01','2019-01-25','No. 1, Spring 2019','Tickets may form and plan before filing, but not campaign','Asked before applications opened.','Advisory.Opinion1.2019.docx'),
('SP-2019-02','2019-02-03','No. 2, Spring 2019','Donor details must be listed, or their absence explained','A question about what to collect from donors under the new code.','Advisory-Opinion-2.docx'),
('SP-2019-03','2019-02-22','No. 3, Spring 2019','Approved tickets may start to raise money','Asked by the Vision ticket.','Advisory-Opinion-3.pdf'),
('SP-2019-04','2019-02-22','No. 4, Spring 2019','A campaign launch at a restaurant is allowed','Asked by the Vision ticket.','Advisory-Opinion-4.pdf'),
('SP-2019-05','2019-03-01','No. 5, Spring 2019','Explains complaints and penalty points','Points below ten had no other effect. The Commission’s point system is attached; this copy may be a later version.','Advisory-Opinion-5.pdf'),
('SP-2019-06','2019-03-18','No. 6, Spring 2019','Shirts may go to campaign members only','Shirts worth more than $2 could not go to students in general. Asked by the Vision ticket.','Advisory-Opinion-6.docx'),
('SP-2019-07','2019-03-26','No. 7, Spring 2019','QR codes on handouts are not allowed','Asked by the Bridge IU ticket. In 2020 the Commission took the opposite view (AO-SP-2020-01).','Advisory-Opinion-7.pdf'),
('SP-2020-01','2020-04-16','No. 1, Spring 2020','Short links and QR codes to the ballot are allowed','They must lead straight to the ballot. In 2019 the Commission had ruled out QR codes on handouts (AO-SP-2019-07).','Advisory-Opinion-1.pdf'),
('SP-2021-01','2021-03-30','No. 1, Spring 2021','Text messages need a way to opt out, unless the student opted in','An exchange of e-mails between the Inspire ticket and the Commission.',None)):
    case('AO-'+_i,'Advisory Opinion '+_t,X,None,_d,'stated',_o,_n,[('Advisory opinion',UD+_f if _f else UE+'advisory-opinion-one.pdf')]+([('Point system of the Commission',UE+'Point-System.pdf')] if _i=='SP-2019-05' else []))
case('EC-SP-2024-04','Schutte (UNITED) v. FUSE',X,'2024-03-03','2024-03-19','stated','Dismissed','Painting over another ticket’s bridge. The election commission’s e-mail of March 19, 2024 dismisses the complaint and gives no reason.',[('Complaint',W+'Executive/Complaint 01*/Writ*/Ref*/*.pdf')],'missing')
case('EC-SP-2024-08','Sterbcow v. FUSE',X,'2024-02-28','2024-02-28','after','Ruling not found','A campaign e-mail with no way to opt out.',[('Complaint',RF+'EC-SP-2024-08/*initial*.pdf'),('Reply brief',RF+'EC-SP-2024-08/*reply*.pdf')],'missing')
def ex(n): return W+f'Executive/Complaint {n}/'
case('EC-SP-2025-01/02','Cavinder v. EMPOWER (bridge painting)',P,'2025-02-23','2025-03-02','stated','Rejected','The Bylaws did not say whether a painted bridge is “campaign material”, so the ticket got the benefit of the doubt.',[('Complaint 1',ex('01*')+'Initial*/*2025-01 *.pdf'),('Complaint 2',ex('01*')+'Initial*/*2025-02 *.pdf'),('Writ of certiorari',ex('01*')+'Writ*/*writ*.pdf')])
case('EC-SP-2025-03/04','Cavinder v. EMPOWER (bridge painting)',P,'2025-02-27','2025-03-03','after','Withdrawn','Withdrawn after the ruling on complaints 1 and 2. The panel added guidance on ticket liability and sabotage.',[('Complaint 3',ex('03*')+'Initial*/*2025-03 *.pdf'),('Complaint 4',ex('03*')+'Initial*/*2025-04 *.pdf'),('Letter of rescission',ex('03*')+'Writ*/Letter*.pdf'),('Writ of certiorari',ex('03*')+'Writ*/*writ*.pdf')])
case('EC-SP-2025-05','Avellaneda-Yonamine v. ACTION',P,'2025-02-26','2025-03-15','stated','Rejected for lack of jurisdiction','An alleged threat to file complaints unless EMPOWER paid for $130 of donuts did not fit any election violation.',[('Complaint',ex('05')+'Initial*/*.pdf'),('Writ of certiorari',ex('05')+'*writ*.pdf')])
case('EC-SP-2025-06','Avellaneda-Yonamine v. ACTION',P,'2025-02-27','2025-02-27','after','Rejected','Purchases made during campaign conversations were not vote interference. The panel asked Congress to close the loophole.',[('Complaint',ex('06')+'Initial*/*.pdf'),('Writ of certiorari',ex('06')+'*writ*.pdf')])
case('EC-SP-2025-07','Avellaneda-Yonamine v. ACTION',P,'2025-03-02','2025-03-15','after','Rejected','Harassment counts only as part of vote interference, following EC-SP-2025-05.',[('Complaint',ex('07')+'Complaint/*.pdf'),('Writ of certiorari',ex('07')+'Writ*/*writ*.pdf')])
K=W+'Congress/'
case('EC-SP-2025-08','Tyndall v. Kramer',P,'2025-03-09','2025-03-17','after','Responsible; 4 points','Financial statement 13 hours late, a Class C violation.',[('Complaint',K+'Complaint 08/Initial*/*.pdf'),('Writ of certiorari',K+'Complaint 08/*writ*.pdf'),('Reply brief',K+'Complaint 08/*reply*.pdf'),('Final judgment',K+'Complaint 08/*judgment*.pdf')])
N=ex('09')
case('EC-SP-2025-09','Avellaneda-Yonamine v. ACTION',P,'2025-03-09','2025-04-13','after','Not responsible; 0 points','Not enough evidence that ACTION hid meal expenses. The date is that of the last amicus brief.',[('Complaint',N+'Initial*/*.pdf'),('Writ of certiorari',N+'*writ*.pdf'),('Reply brief',N+'Reply*/*.pdf'),('Amicus brief (Mehrzad)',N+'Amicus*/*Mehrzad*.pdf'),('Amicus brief (Cavinder)',N+'Amicus*/*Cavinder*.pdf'),('Amicus brief (Al Baharna)',N+'Amicus*/*Al Baharna*.pdf'),('Final judgment',N+'Final*/*.pdf')])
N=ex('10')
case('EC-SP-2025-10','Mehrzad v. ACTION',P,'2025-03-09','2025-03-30','after','Not responsible; 0 points','Not enough evidence that ACTION hid the cost of a videographer.',[('Complaint',N+'Complaint/*.pdf'),('Writ of certiorari',N+'*writ*.pdf'),('Reply brief',N+'Reply*/*.pdf'),('Final judgment',N+'*judgment*.pdf')])
case('EC-SP-2025-11','Tyndall v. Ayetomowo and Samara',P,'2025-03-10','2025-03-10','after','Accepted for review','Missing financial statements. The final judgment is not in the files, but the certificate of April 2, 2025 marks Samara as disqualified.',[('Complaint',K+'Complaint 11/Initial*/*.pdf'),('Writ of certiorari',K+'Complaint 11/*writ*.pdf'),('Reply brief (Ayetomowo)',K+'Complaint 11/Reply*/Ayet*/*.pdf'),('Reply brief (Samara)',K+'Complaint 11/Reply*/Sam*/*.pdf')],'missing')
V=A+'2025-26/Fall Election Complaints/Complaint 01/'
case('EC-FP-2025-01','Tyndall v. Elinkowski and others',P,'2025-10-01','2025-10-01','after','Denied for lack of standing','Missing statements from candidates who had not won could not affect the result. The panel later corrected one word. The writ counts eight complaints; seven are in the files.',[(f'Complaint 1({x})',V+f'Initial*/1({x})/*.pdf') for x in 'abcdefg']+[('Writ of certiorari',V+'Writ of Certiorari.pdf'),('Writ of certiorari (revised)',V+'Writ of Certiorari (Revised).pdf')])
V=A+'2025-26/Spring Election Complaints/'
case('AO-SP-2025-01','Advisory Opinion No. 1, Spring 2025',D,None,'2025-02-24','stated','Single text messages likely count toward the limits','Asked whether the limits on repeated campaign messages cover texts to one person, or only group chats. The opinion says it does not bind anyone and that the Court decides.',[('Advisory opinion','sources/iustug2/files/election__1-advisory-opinion-spring-2025.pdf')])
case('AO-SP-2026-01','Advisory Opinion No. 1, Spring 2026',D,None,'2026-02-06','stated','Advisory','Old campaign Instagram accounts: allowed during the campaign, risky before it. The date is from EC-SP-2026-01.',[('Advisory opinion',V+'Executive/Complaint 01/Initial*/#1*.pdf')])
O=V+'Executive/Complaint 01/'
case('EC-SP-2026-01','Lee (FORWARD) v. EMPOWER',P,'2026-03-05','2026-03-13','after','Not responsible; 0 points','Using an old campaign Instagram account to gather signatures was not early campaigning. Printed with docket SBSC-SP-2026-03, as are complaints 4 and 5.',[('Complaint',O+'Initial*/Initial*.pdf'),('Writ of certiorari',O+'Writ*.pdf'),('Reply brief',O+'Reply*/Reply Brief.pdf'),('Amicus brief',O+'Amicus*.pdf'),('Sur-reply',O+'Sur*.pdf'),('Opinion',O+'Opinion.pdf')])
O=V+'Congress/Complaint 02 & 03/'
case('EC-SP-2026-02/03','Tyndall v. Gray; Tyndall v. Kramer',P,'2026-03-07','2026-03-08','file','Withdrawn','The Election Director had the filing deadline wrong.',[('Complaint 2',O+'Initial complaint 02/*.pdf'),('Complaint 3',O+'Initial complaint 03/*.pdf'),('Letter of rescission',O+'Letter*.pdf')])
O=V+'Executive/Complaint '
case('EC-SP-2026-04','Lee (FORWARD) v. EMPOWER',P,'2026-03-07','2026-03-07','after','Denied','Photos left on an old campaign account were not a campaign expenditure.',[('Complaint',O+'04/Initial*/*.pdf'),('Writ of certiorari',O+'04/Writ*.pdf')])
case('EC-SP-2026-05','Lee (FORWARD) v. EMPOWER',P,'2026-03-07','2026-03-23','after','Responsible; 0-point warning','A candidate’s own spending should have been reported more clearly, but the Bylaws were ambiguous.',[('Complaint',O+'05/Initial*/*.pdf'),('Writ of certiorari',O+'05/Writ*.pdf'),('Reply brief',O+'05/Reply*/EMPOWER*.pdf'),('Final judgment',O+'05/Final*.pdf')])
case('EC-SP-2026-06','Tyndall v. EMPOWER',P,'2026-03-07','2026-03-08','file','Withdrawn','Withdrawn with complaints 2 and 3.',[('Complaint',O+'06/Initial*/*.pdf'),('Letter of rescission',O+'06/Letter*.pdf')])
V=B+'Elections/Fall Election Complaints/EC-FA-2026-01/'
case('EC-FA-2026-01','Cavinder v. Stock',P,'2026-09-28','2026-09-30','file','Denied for lack of standing','A losing candidate’s late statement could not affect the result, following EC-FP-2025-01.',[('Complaint',V+'Int*.pdf'),('Writ of certiorari',V+'Writ*.pdf')])

EFFECT={'SBSC-2024-04':[['byl/3-5-4.6','held unconstitutional']],'SBSC-2025-01':[['byl/3-9-3','deadline extended by injunction']]}
def ocr(f):
    c='sources/.cache/ocr/'+hashlib.md5(open(f,'rb').read()).hexdigest()+'.txt'
    if not os.path.exists(c):
        os.makedirs(os.path.dirname(c),exist_ok=True); n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',f],capture_output=True,text=True).stdout)[1]); t=''
        for i in range(1,n+1):
            g=subprocess.run(['pdftoppm','-r','250','-gray','-f',str(i),'-l',str(i),'-singlefile',f],capture_output=True).stdout
            t+=subprocess.run([os.path.expanduser('~/.local/bin/tesseract'),'-','-','--psm','4'],input=g,capture_output=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'}).stdout.decode()+'\n\n'
        open(c,'w').write(t)
    return open(c).read()
def flow(t):   # undo PDF line wrapping: join lines until one ends a sentence or a new item starts
    o=[]; gap=True
    for l in t.replace('\f','\n').split('\n'):
        l=re.sub(r'[\s\u200b]+',' ',l).strip()
        if not l: gap=True; continue
        if re.fullmatch(r'(page )?\d+( of \d+)?|\d+/\d+/\d+, .*|https?://\S+( \d+/\d+)?',l,re.I): continue
        new=re.match(r'(\(?[a-zA-Z0-9]{1,3}[.)] |[●•⁂▪]|Section \d|[IVX]+\. )',l) or l.isupper()
        if o and not new and not o[-1].isupper() and (not gap or not re.search(r'[.!?:”"]\d*$',o[-1])) and (len(o[-1])>58 or l[0].islower()): o[-1]=(o[-1][:-1] if re.search(r'[a-z]-$',o[-1]) and l[0].islower() else o[-1]+' ')+l
        else: o.append(l)
        gap=False
    return '\n'.join(o)
def hide(t):   # contact details are not part of the record
    t=re.sub(r'https://mail\.google\S*(?: ?iu\.ed\S*)?(?: [\w| ]{0,6}\w{5,}&view=\S*)?','[mailbox link removed]',t)
    t=re.sub(r'[\w.+-]+@[\w-]+\.[\w.-]*\w','[e-mail removed]',t); t=re.sub(r'(?<![\d-])\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)','[phone removed]',t)
    return re.sub(r'\b(?:\d{1,3}\.){3}\d{1,3}\b','[address removed]',t)
def part(t,cut,lab):   # the piece between two phrases, both included
    if not cut: return t
    a,b=cut.split('#'); f=lambda x:re.compile(r'\s+'.join(map(re.escape,x.split()))); m=f(a).search(t); n=m and f(b).search(t,m.end())
    if not n: raise SystemExit(f'{lab}: {cut} not found')
    return t[m.start():n.end()]
WANT={}
for l in open(WB+'want.txt'):
    if '|' in l: t,u=l.strip().split('|',1); WANT[t+'-'+u.split('/')[-1]]=f'https://web.archive.org/web/{t}/{u}'
def web(f):   # a page of the old website: the text between its menu and its footer
    t=re.sub(r'\s+',' ',open(f,encoding='cp1252').read()); t=re.sub(r'(?i)<p\b[^>]*>|</p>|<br[^>]*>\s*<br[^>]*>','\n',t); t=html.unescape(re.sub('<[^>]+>','',t)); t=t[t.rindex('IUSA Supreme Court Decisions')+28:]; t=re.split(r'\[\s*TOP',t)[0]
    return '\n'.join(x for x in (re.sub(r'\s+',' ',l).strip(' []') for l in t.split('\n')) if x)
PRIV={'doc__Complaint-Four.pdf':r'Maci\s+Pickering','doc__Complaint-Form-5.pdf':r'Maci\s+Pickering','doc__Request-for-Review1.pdf':r'Marsha(?:\s+Koda)?|Koda|Makayla'}   # people who only received an e-mail; for the petition, high school students, so its copy is not linked either
CATA={x['title']:x['id'] for x in json.load(open('data/iudc-catalogue.json'))}
def read(j):
    lab,pat=j; cut=''
    if re.search(r'\.(docx|txt)#',pat): pat,cut=pat.split('#',1)
    if pat.startswith(IT):
        if '@' in pat: q=pat.split('@')[1].split('/')[0]; pat=IT+next(i for t,i in CATA.items() if t.startswith(q+' '))+'/*.txt'
        fs=sorted(glob.glob(pat)); d=os.path.dirname(fs[0]); t=part(hide('\n\n'.join(open(f).read() for f in fs)),cut,lab)
        return dict(label=lab,file=d.split('/',1)[1],md5=hashlib.md5(t.encode()).hexdigest(),how='OCR',text=flow(t),url='https://digitalcollections.iu.edu/concern/archival_materials/'+os.path.basename(d))
    if cut: r=read((lab,pat)); r['text']=part(r['text'],cut,lab); return r
    o=pat.endswith('!'); fs=sorted(glob.glob(re.sub(r'\(([a-g]|Revised)\)',r'(\1)',pat.rstrip('!')).replace('#','[#]')))
    if len(fs)!=1: raise SystemExit(f'{lab}: {pat} matched {len(fs)} files {fs}')
    f=fs[0]; how='file text'
    if f.endswith('.docx'): t='\n'.join(re.sub(r'[\t ]+',' ',x).strip() for x in conv(f).split('\n') if x.strip())
    elif f.endswith('.html'): t=web(f)
    else:
        t='' if o else subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
        if sum(c.isalpha() for c in t)<60: t=ocr(f); how='OCR'
        t=flow(t)
    if os.path.basename(f) in PRIV: t=re.sub(PRIV[os.path.basename(f)],'[name removed]',t)
    return dict(label=lab,file=f.split('/',1)[1],md5=hashlib.md5(open(f,'rb').read()).hexdigest(),how=how,text=hide(t),**({} if 'Request-for-Review1' in f else dict(url=SITE[os.path.basename(f)]) if f.startswith(U) else dict(url=WANT[os.path.basename(f)]) if f.startswith(WB) else dict(url=IAU[os.path.basename(f)]) if f.startswith('sources/ia/') else {}))
# News reports of a case (Indiana Daily Student); only the links are kept, not the stories.
NEWS={'SBSC-2002-01':[('IUSA settles election dispute','2002/03/iusa-settles-election-dispute'),('Election flawed','2002/03/election-flawed'),('A justice resigns','2002/03/iusa-supreme-court-justice-resigns-indicates-failures')],
'SBSC-2004-02':[('Court denies Big Red, hands win to Crimson','2004/03/court-denies-big-red-hands-win-to-crimson')],
'SBSC-2008-03':[('IUSA Supreme Court disqualifies winning Kirkwood ticket','2008/04/iusa-supreme-court-disqualifies-winning-kirkwood-ticket')],
'SBSC-2008-05':[('Petitions filed against IUSA code','2008/04/petitions-filed-against-iusa-code')],
'SBSC-2013-02':[('SPARC to remain on IUSA ballot','2013/03/sparc-to-remain-on-iusa-ballot')],
'SBSC-2015-04':[('Amplify disqualification upheld by IUSA Supreme Court','2015/04/amplify-disqualification-upheld-by-iusa-supreme-court')],
'SC-2010':[('New petition alleges IUSA Funding Board violates bylaws','2010/03/new-petition-alleges-iusa-funding-board-violates-bylaws'),('IUSA withdraws petition against Funding Board','2010/04/iusa-withdraws-petition-against-funding-board')],
'SC-2016':[('IUSA Supreme Court heard appeals Wednesday','2016/04/iusa-supreme-court-heard-appeals-wednesday'),('Supreme Court rules REAL wins IUSA elections','2016/04/supreme-court-rules-real-wins-iusa-elections')],
'SBSC-2017-01':[('IUSA Supreme Court grants portion of petition','2017/03/iusa-supreme-court-grants-portion-of-petition')],
'SBSC-2018-03':[('Voice IUSA declared official winner','2018/04/voice-iusa-declared-official-winner-of-student-government-election')],
'SBSC-2021-09':[('IUSG Supreme Court rules executive branch can spend money','2022/02/iusg-supreme-court-rules-executive-branch-can-spend-money-in-times-of-congressional-illegitimacy')],
'SBSC-2022-01':[('Why six candidates’ seats were voided','2022/10/six-iu-student-government-congressional-candidates-seats-voided-court-case')],
'SBSC-2024-03':[('FUSE wins IUSG election after UNITED’s disqualification','2024/04/fuse-wins-iusg-election-after-united-s-disqualification')]}
RN={'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7}
def cites(t):
    b=[];c=[]; t=t.split('\nAppendix\n')[0]   # SBSC-2008-05 reprints rulings under older constitutions
    for m in re.finditer(r'(?:§+|(?<!U\.S\. )R\.? ?B\.?)[ §A]*((?:\d{1,2}-\d{1,2}-\d{1,2}(?:\.\d+)?(?: ?\([\w.]{1,4}\))*(?:,? (?:and|to|or) |[,;] |–)?(?:§+ ?)?)+)',t): b+=re.findall(r'(?<![\d-])(\d{1,2}-\d{1,2}-\d{1,2}(?:\.\d+)?)(?![\d-])',m[1])
    for m in re.finditer(r'Art(?:icle|\.)?\.? ?([IV]+|\d)\b[.,]*,? ?(?:§+|[Ss]ec(?:tions?|\.))\.? ?(\d+)((?:,? (?:and|&) ?\d+)*)',t):
        if re.search(r'U\. ?S\.? Const|United States Constitution',t[max(0,m.start()-40):m.end()+30]): continue
        a=RN.get(m[1]) or (int(m[1]) if m[1].isdigit() else None)
        if a: c+=[(a,int(m[2]))]+[(a,int(x)) for x in re.findall(r'\d+',m[3])]
    return b,c
if __name__=='__main__':
    jobs=[(c,d) for c in C for d in c['docs']]
    with cf.ThreadPoolExecutor(10) as x: R=list(x.map(lambda j:read(j[1]),jobs))
    for c in C: c['docs']=[]
    for (c,_),r in zip(jobs,R): c['docs'].append(r)
    CT=re.compile(r'decision|(?<!’s )opinion|ruling|judgment|writ of|denial|dismissal|order|dissent',re.I)
    for c in C:
        c['court']=[i for i,d in enumerate(c['docs']) if CT.search(d['label']) and not re.search(r'Director’s|Commission’s|Complaint \d|Order granting review',d['label'])]
        for k in('b','c'): c['cites_'+k]=[]
        seen={}
        for i,d in enumerate(c['docs']):
            b,cc=cites(d['text']); w='court' if i in c['court'] else 'parties'
            for x in ['b/'+y for y in b]+[f'c/{y[0]}/{y[1]}' for y in cc]:
                if seen.get(x)!='court': seen[x]=w
        c['cites']=[dict(ref=k,by=v) for k,v in seen.items()]; del c['cites_b'],c['cites_c']
        filed=[d for i,d in enumerate(c['docs']) if i not in c['court']]
        c['effects']=EFFECT.get(c['id'],[]); c['news']=[dict(title=a,url='https://www.idsnews.com/article/'+b) for a,b in NEWS.get(c['id'],[])]
        c['status']=c['status'] or ('complete' if filed else 'final')
    json.dump(sorted(C,key=lambda c:(c['decided'],c['id'])),open('data/cases.json','w'),ensure_ascii=False,indent=1)
    import collections
    print(len(C),'cases',len(R),'documents',dict(collections.Counter(c['status'] for c in C)),dict(collections.Counter(c['basis'] for c in C)),dict(collections.Counter(d['how'] for d in R)))
    short=[(c['id'],d['label'],len(d['text'])) for c in C for d in c['docs'] if len(d['text'])<300]; print('short:',short)
