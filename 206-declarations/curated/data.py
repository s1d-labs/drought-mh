"""Hand-typed lists, copied from the GR texts and Parliament annexures in raw/. Counts are checked in build_csv.py.
Names are today's names. Old names: Ahmednagar = Ahilyanagar, Aurangabad = Chhatrapati Sambhajinagar, Osmanabad = Dharashiv."""

# --- GR of 31 Oct 2018 (Revenue and Forest Department), Appendix A. district: (severe talukas, moderate talukas)
GR2018 = {
 "Pune": ([], ["Ambegaon", "Purandar", "Velhe", "Baramati", "Daund", "Indapur", "Shirur"]),
 "Sangli": (["Jat", "Kavathemahankal", "Khanapur-Vita", "Atpadi", "Tasgaon"], []),
 "Satara": (["Man"], ["Koregaon", "Phaltan"]),
 "Solapur": (["Karmala", "Madha", "Malshiras", "Mangalvedhe", "Pandharpur", "Sangola", "Akkalkot", "Mohol", "South Solapur"], []),
 "Palghar": (["Palghar", "Talasari", "Vikramgad"], []),
 "Dhule": (["Dhule", "Sindkheda"], ["Shirpur"]),
 "Jalgaon": (["Amalner", "Bhadgaon", "Bhusawal", "Bodwad", "Chalisgaon", "Chopda", "Jalgaon", "Jamner", "Muktainagar", "Pachora", "Parola", "Raver", "Yawal"], []),
 "Nandurbar": (["Nandurbar", "Navapur", "Shahada"], ["Taloda"]),
 "Nashik": (["Baglan", "Malegaon", "Nandgaon", "Sinnar"], ["Deola", "Igatpuri", "Nashik", "Chandwad"]),
 "Ahilyanagar": (["Karjat", "Ahilyanagar", "Nevasa", "Parner", "Pathardi", "Rahata", "Rahuri", "Sangamner", "Shevgaon", "Shrigonda", "Jamkhed"], []),
 "Chhatrapati Sambhajinagar": (["Chhatrapati Sambhajinagar", "Gangapur", "Khultabad", "Paithan", "Phulambri", "Sillod", "Soegaon", "Vaijapur", "Kannad"], []),
 "Beed": (["Ashti", "Beed", "Dharur", "Georai", "Majalgaon", "Shirur-Kasar", "Wadwani", "Ambejogai", "Kaij", "Parli", "Patoda"], []),
 "Jalna": (["Ambad", "Badnapur", "Bhokardan", "Ghansawangi", "Jafrabad", "Jalna", "Partur"], []),
 "Nanded": (["Mukhed", "Deglur"], ["Umri"]),
 "Dharashiv": (["Lohara", "Kalamb", "Dharashiv", "Paranda", "Tuljapur", "Washi", "Bhum"], []),
 "Parbhani": (["Manwat", "Pathri", "Sonpeth", "Palam", "Parbhani", "Selu"], []),
 "Hingoli": (["Hingoli", "Sengaon"], ["Kalamnuri"]),
 "Latur": ([], ["Shirur-Anantpal"]),
 "Akola": ([], ["Balapur", "Barshitakli", "Murtizapur", "Telhara", "Akola"]),
 "Amravati": (["Morshi"], ["Achalpur", "Chikhaldara", "Warud", "Anjangaon-Surji"]),
 "Buldhana": (["Khamgaon", "Lonar", "Nandura", "Sangrampur", "Shegaon", "Malkapur", "Sindkhed Raja"], ["Motala"]),
 "Washim": ([], ["Risod"]),
 "Yavatmal": (["Babhulgaon", "Darwha", "Kalamb", "Mahagaon", "Umarkhed", "Ralegaon"], ["Kelapur", "Maregaon", "Yavatmal"]),
 "Chandrapur": (["Chimur"], ["Brahmapuri", "Nagbhid", "Rajura", "Sindewahi"]),
 "Nagpur": (["Katol", "Kalameshwar"], ["Narkhed"]),
 "Wardha": ([], ["Ashti", "Karanja"]),
}

# --- GR of 25 Sep 2026 (Relief and Rehabilitation Department), Appendix 1, Trigger-1: district -> (division, talukas)
GR2026 = {
 "Raigad": ("Konkan", ["Shrivardhan"]),
 "Ratnagiri": ("Konkan", ["Ratnagiri", "Sangameshwar", "Rajapur"]),
 "Sindhudurg": ("Konkan", ["Sawantwadi", "Dodamarg", "Kankavli", "Kudal", "Vaibhavwadi", "Malvan", "Devgad", "Vengurla"]),
 "Nashik": ("Nashik", ["Malegaon", "Baglan", "Kalwan", "Nandgaon", "Surgana", "Igatpuri", "Peth", "Sinnar", "Yeola", "Deola"]),
 "Dhule": ("Nashik", ["Dhule", "Sakri", "Sindkheda", "Shirpur"]),
 "Jalgaon": ("Nashik", ["Erandol", "Parola", "Dharangaon", "Chopda", "Pachora", "Jamner", "Jalgaon", "Bhadgaon", "Amalner", "Raver", "Chalisgaon", "Bhusawal", "Bodwad", "Muktainagar", "Yawal"]),
 "Nandurbar": ("Nashik", ["Akkalkuwa", "Shahada", "Nandurbar", "Navapur", "Taloda", "Akrani"]),
 "Ahilyanagar": ("Nashik", ["Ahilyanagar", "Parner", "Shrigonda", "Karjat", "Jamkhed", "Shevgaon", "Pathardi", "Nevasa", "Rahuri", "Sangamner", "Akole", "Kopargaon", "Shrirampur", "Rahata"]),
 "Pune": ("Pune", ["Bhor", "Velhe", "Khed", "Shirur", "Baramati", "Indapur", "Daund", "Purandar"]),
 "Solapur": ("Pune", ["North Solapur", "South Solapur", "Barshi", "Akkalkot", "Mohol", "Madha", "Karmala", "Pandharpur", "Sangola", "Malshiras", "Mangalvedha"]),
 "Sangli": ("Pune", ["Miraj", "Atpadi", "Jat", "Kavathemahankal"]),
 "Satara": ("Pune", ["Satara", "Khatav", "Man", "Phaltan", "Khandala", "Mahabaleshwar"]),
 "Kolhapur": ("Pune", ["Panhala", "Radhanagari", "Gaganbawada", "Bhudargad", "Ajra", "Chandgad"]),
 "Chhatrapati Sambhajinagar": ("Chhatrapati Sambhajinagar", ["Chhatrapati Sambhajinagar", "Kannad", "Soegaon", "Paithan", "Vaijapur", "Gangapur", "Khultabad", "Sillod", "Phulambri"]),
 "Jalna": ("Chhatrapati Sambhajinagar", ["Badnapur", "Ghansawangi", "Ambad", "Jalna", "Partur", "Mantha", "Bhokardan", "Jafrabad"]),
 "Beed": ("Chhatrapati Sambhajinagar", ["Beed", "Georai", "Majalgaon", "Kaij", "Ambejogai", "Parli", "Ashti", "Patoda", "Shirur-Kasar", "Dharur", "Wadwani"]),
 "Latur": ("Chhatrapati Sambhajinagar", ["Latur", "Ausa", "Ahmedpur", "Nilanga", "Udgir", "Chakur", "Renapur", "Shirur-Anantpal", "Deoni", "Jalkot"]),
 "Dharashiv": ("Chhatrapati Sambhajinagar", ["Dharashiv", "Kalamb", "Bhum", "Washi", "Tuljapur", "Lohara", "Paranda", "Omerga"]),
 "Nanded": ("Chhatrapati Sambhajinagar", ["Nanded", "Biloli", "Kandhar", "Loha", "Hadgaon", "Bhokar", "Deglur", "Kinwat", "Himayatnagar", "Mahur", "Dharmabad", "Umri", "Ardhapur", "Naigaon"]),
 "Parbhani": ("Chhatrapati Sambhajinagar", ["Purna", "Palam", "Parbhani", "Sonpeth", "Jintur", "Gangakhed", "Selu", "Manwat", "Pathri"]),
 "Hingoli": ("Chhatrapati Sambhajinagar", ["Hingoli", "Aundha Nagnath", "Kalamnuri", "Sengaon", "Vasmat"]),
 "Buldhana": ("Amravati", ["Jalgaon Jamod", "Sangrampur", "Chikhli", "Deulgaon Raja", "Mehkar", "Buldhana", "Sindkhed Raja", "Lonar", "Khamgaon", "Shegaon", "Malkapur", "Motala", "Nandura"]),
 "Amravati": ("Amravati", ["Amravati", "Bhatukali", "Chandur Railway", "Nandgaon Khandeshwar", "Dhamangaon Railway", "Achalpur", "Anjangaon-Surji", "Tiosa", "Dharni", "Chikhaldara", "Warud", "Morshi", "Chandur Bazar", "Daryapur"]),
 "Akola": ("Amravati", ["Akot", "Akola", "Patur", "Telhara", "Murtizapur", "Balapur", "Barshitakli"]),
 "Washim": ("Amravati", ["Washim", "Risod", "Malegaon", "Mangrulpir", "Karanja", "Manora"]),
 "Yavatmal": ("Amravati", ["Yavatmal", "Babhulgaon", "Kalamb", "Darwha", "Digras", "Ner", "Pusad", "Umarkhed", "Mahagaon", "Wani", "Maregaon", "Zari-Jamani", "Kelapur", "Ghatanji", "Ralegaon", "Arni"]),
 "Wardha": ("Nagpur", ["Wardha", "Selu", "Deoli", "Arvi", "Samudrapur", "Hinganghat", "Ashti"]),
 "Nagpur": ("Nagpur", ["Nagpur Rural", "Kamthi", "Savner", "Parseoni", "Mauda", "Bhiwapur", "Kalameshwar", "Katol", "Ramtek", "Hingna", "Umred", "Kuhi", "Narkhed", "Nagpur Urban"]),
 "Bhandara": ("Nagpur", ["Bhandara", "Pauni", "Lakhandur"]),
 "Gondia": ("Nagpur", ["Tirora"]),
 "Chandrapur": ("Nagpur", ["Chandrapur", "Bhadravati", "Gondpipri", "Rajura", "Korpana", "Mul", "Warora", "Saoli", "Chimur", "Nagbhid", "Sindewahi", "Pombhurna"]),
 "Gadchiroli": ("Nagpur", ["Gadchiroli", "Chamorshi"]),
}
GR2026_COUNTS = {"Raigad":1,"Ratnagiri":3,"Sindhudurg":8,"Nashik":10,"Dhule":4,"Jalgaon":15,"Nandurbar":6,"Ahilyanagar":14,"Pune":8,"Solapur":11,
 "Sangli":4,"Satara":6,"Kolhapur":6,"Chhatrapati Sambhajinagar":9,"Jalna":8,"Beed":11,"Latur":10,"Dharashiv":8,"Nanded":14,"Parbhani":9,"Hingoli":5,
 "Buldhana":13,"Amravati":14,"Akola":7,"Washim":6,"Yavatmal":16,"Wardha":7,"Nagpur":14,"Bhandara":3,"Gondia":1,"Chandrapur":12,"Gadchiroli":2}

# --- Press lists, 2026 additions (news; the GR texts of these were not read)
ADD_14OCT2026 = {  # 39 talukas, Trigger-2 round; news18marathi and mahamtb, 14-15 Oct 2026
 "Palghar": ["Jawhar", "Mokhada", "Talasari"], "Ratnagiri": ["Lanja", "Mandangad", "Khed"],
 "Nashik": ["Trimbakeshwar", "Chandwad", "Niphad"], "Pune": ["Ambegaon", "Junnar"],
 "Sangli": ["Shirala", "Walwa", "Khanapur-Vita", "Tasgaon", "Kadegaon", "Palus"],
 "Satara": ["Patan", "Jaoli", "Wai", "Koregaon", "Karad"], "Kolhapur": ["Shahuwadi", "Shirol"],
 "Nanded": ["Mukhed", "Mudkhed"], "Wardha": ["Karanja"], "Bhandara": ["Mohadi", "Tumsar"],
 "Gondia": ["Amgaon", "Deori", "Salekasa", "Gondia", "Arjuni-Morgaon", "Sadak-Arjuni", "Goregaon"],
 "Chandrapur": ["Jiwati", "Brahmapuri", "Ballarpur"],
}
ADD_19NOV2026 = {"Palghar": ["Wada", "Vikramgad"], "Nashik": ["Dindori"], "Ratnagiri": ["Chiplun"], "Kolhapur": ["Hatkanangale", "Gadhinglaj"]}
ADD_7DEC2026 = {"Kolhapur": ["Kagal", "Karveer"], "Raigad": ["Karjat", "Pen", "Tala", "Mahad"]}

# --- 23 Oct 2023 press list of 42 talukas found qualified before the cabinet decision of 31 Oct 2023 (NOT the final 40)
CAND2023 = {
 "Solapur": ["Karmala", "Madha", "Barshi", "Malshiras", "Sangola"], "Chhatrapati Sambhajinagar": ["Chhatrapati Sambhajinagar", "Soegaon"],
 "Jalna": ["Jalna", "Bhokardan", "Badnapur", "Ambad", "Mantha"], "Beed": ["Wadwani", "Dharur", "Ambejogai"], "Latur": ["Renapur"],
 "Dharashiv": ["Washi", "Dharashiv", "Lohara"], "Nandurbar": ["Nandurbar"], "Dhule": ["Sindkheda"], "Jalgaon": ["Chalisgaon"],
 "Buldhana": ["Buldhana", "Lonar"], "Nashik": ["Malegaon", "Sinnar", "Yeola"],
 "Pune": ["Shirur", "Mulshi", "Daund", "Purandar", "Velhe", "Baramati", "Indapur"], "Satara": ["Wai", "Khandala"],
 "Kolhapur": ["Hatkanangale", "Gadhinglaj"], "Sangli": ["Shirala", "Kadegaon", "Khanapur-Vita", "Miraj"],
}

# --- Parliament annexures: district lists (no taluka names). (year, season, date, districts, note, answer id)
OLD = {"Ahmadnagar": "Ahilyanagar", "Ahmednagar": "Ahilyanagar", "Aurangabad": "Chhatrapati Sambhajinagar", "Osmanabad": "Dharashiv",
       "Nasik": "Nashik", "Amaravati": "Amravati", "Goandia": "Gondia", "Admednagar": "Ahilyanagar", "Amrawati": "Amravati", "Buldana": "Buldhana"}
PARL = [
 (2012, "Rabi 2011-12", "", ["Nasik","Dhule","Nandurbar","Ahmednagar","Pune","Satara","Sangli","Solapur","Osmanabad","Latur","Amravati","Buldhana","Nagpur","Gondia","Gadchiroli"],
  "15 districts, 7,753 villages (RS answer 22 May 2012)", "rs-s225-U4964-180396"),
 (2012, "Kharif 2012", "2012-08-23", ["Ahmadnagar","Akola","Amravati","Aurangabad","Beed","Buldhana","Dhule","Gadchiroli","Hingoli","Jalgaon","Jalna","Kolhapur","Latur","Nandurbar","Nanded","Nasik","Osmanabad","Parbhani","Pune","Sangli","Satara","Solapur","Wardha","Washim","Yavatmal"],
  "first notice: 122 talukas, listed as 25 districts (RS annexure 7 Sep 2012)", "rs-s226-U2953-183913"),
 (2012, "Kharif 2012", "2012-10-25", ["Nasik","Dhule","Jalgaon","Ahmadnagar","Pune","Satara","Sangli"],
  "7 districts of the 125 talukas in 16 districts (RS annexure 3 May 2013)", "rs-s228-U4048-192178"),
 (2012, "Kharif 2012", "2012-10-30", ["Buldhana","Aurangabad","Jalna","Parbhani","Hingoli","Nanded","Beed","Latur","Osmanabad"],
  "9 districts of the 125 talukas in 16 districts (RS annexure 3 May 2013)", "rs-s228-U4048-192178"),
 (2013, "Rabi 2012-13", "", ["Pune","Satara","Sangli","Ahmadnagar","Aurangabad","Jalna","Beed","Osmanabad","Solapur"],
  "9 districts, 3,905 villages (RS annexure 3 May 2013)", "rs-s228-U4048-192178"),
 (2015, "Kharif 2015", "", ["Nashik","Dhule","Nandurbar","Jalgaon","Ahmednagar","Pune","Satara","Sangli","Aurangabad","Jalna","Beed","Latur","Osmanabad","Nanded","Parbhani","Hingoli","Buldhana","Akola","Yavatmal","Nagpur","Gadchiroli"],
  "21 districts, 15,747 villages (LS annexure 26 Apr 2016)", "ls16-s8-S21-26.04.2016"),
 (2016, "Kharif 2015 (added)", "2016-04-25", ["Amaravati","Washim","Wardha","Bhandara","Chandrapur","Goandia"],
  "districts added by the State on 25 Apr 2016; the annexure states 28 districts but names 27 (LS annexure 22 Nov 2016)", "ls16-s10-S92-22.11.2016"),
 (2016, "Rabi 2015-16", "", ["Solapur","Ahmednagar"], "2 districts (LS annexure 22 Nov 2016)", "ls16-s10-S92-22.11.2016"),
]

# --- GRs known from the texts read (date, number, department, subject, url, how found)
GRLIST = [
 ("2018-10-31", "SCY-2018/PK 89/M-7", "Revenue and Forest Department (Relief and Rehabilitation)",
  "Declaring drought in 151 talukas of the State, kharif 2018 (112 severe, 39 moderate); Appendix A lists the talukas",
  "https://www.sndt.ac.in/pdf/exam-section/circular/2019/drought-situation-gr-and-list-of-taluka.pdf",
  "copy of the GR on a university site, found by web search; read in full; file code 201810311722349219 on the GR site"),
 ("2018-10-23", "SCY-2018/PK 89/M-7", "Revenue and Forest Department (Relief and Rehabilitation)",
  "Second trigger applied in 180 talukas; named in the GR of 31 Oct 2018 (reference 5). Text not read", "",
  "named in the GR of 31 Oct 2018"),
 ("2017-10-07", "Sankirna-2017/PK 173/2017/M-7", "Revenue and Forest Department",
  "Drought management procedure under the Drought Management Code 2016. Named in the GRs of 2018 and 2026. Text not read", "",
  "named in the GR of 31 Oct 2018"),
 ("2018-06-28", "Sankirna-2017/PK 173/2017/M-7", "Revenue and Forest Department",
  "Drought management procedure (second GR). Named in the GRs of 2018 and 2026. Text not read", "",
  "named in the GR of 31 Oct 2018"),
 ("2021-10-18", "SCY-2021/PK 100/M-7 (letter)", "Revenue and Forest Department",
  "Government letter on drought procedure. Named in the GR of 25 Sep 2026. Text not read", "",
  "named in the GR of 25 Sep 2026"),
 ("2023-10-31", "SCY-2023/PK 37/M-7", "Revenue and Forest Department (Relief and Rehabilitation)",
  "GR of the 2023 declaration: drought in 40 talukas (24 severe, 16 moderate). Number and date taken from reference 4 of the GR of 25 Sep 2026. Text and taluka list not found",
  "", "named in the GR of 25 Sep 2026; date also in news of 31 Oct 2023"),
 ("2023-11-10", "SCY-2023/PK 37/M-7 (unverified)", "Revenue and Forest Department",
  "Drought-like conditions in 1,021 revenue circles outside the 40 talukas. Date and number come from a web search summary of a PDF on a bank site that did not open from the box. Not verified", "",
  "web search summary only"),
 ("2026-09-25", "Samiti-2026/PK 82/Madat-2", "Relief and Rehabilitation Department",
  "Kharif 2026, Trigger-1: drought declared in 265 talukas, with 12 relief measures; Appendix 1 lists the talukas",
  "https://gr.maharashtra.gov.in/Site/Upload/Government%20Resolutions/Marathi/202609261117494941.pdf",
  "exact address taken from a public page (eshala.in/dushkal-jahir-gr); read in full; signed 26 Sep 2026"),
 ("2026-10-14", "not seen", "Relief and Rehabilitation Department",
  "Kharif 2026, Trigger-2: 39 more talukas, total 304 (some outlets say 305). GR not opened; list from the press",
  "https://www.mahamtb.com/Encyc/2026/10/15/maharashtra-drought-affected-talukas-2026-maharashtra-drought-affected-talukas-304-trigger-2-2026.php",
  "news (date of the press note; one outlet names a GR of 28 Oct 2026)"),
 ("2026-11-19", "not seen", "Relief and Rehabilitation Department",
  "Six more talukas, total 310. GR not opened", "https://indianopinion.org/maharashtra-drought-tally-hits-310-as-six-talukas-added/", "news"),
 ("2026-12-07", "not seen", "Relief and Rehabilitation Department",
  "Six more talukas, total 316 (announced 6 Dec). GR not opened", "https://english.bombaysamachar.com/mumbai/maharashtra-six-more-talukas-drought-hit-316/", "news"),
]
