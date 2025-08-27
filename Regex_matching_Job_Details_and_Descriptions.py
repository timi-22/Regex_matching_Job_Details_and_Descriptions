import re

def extract_experience(text):
    # Only match if experience-related words appear after
    experience_pattern = r"(\b\d{1,2}(?:\+\s*|\s*-\s*\d{1,2})?\s*(?:years?|months?)\s+(?:of\s+)?(?:experience|required|preferred|expertise|background|industry experience|industry expertise))"
    
    matches = re.findall(experience_pattern, text, re.IGNORECASE)
    return matches

# Example Job Descriptions
text = """
We require 6+ years experience in software development.
Candidates with 8 - 6 years experience are encouraged to apply.
Minimum 7 years experience needed.
Looking for someone with at least 7 months experience.
Should be able to get 16 years of allowance.
Is eligible for 12 months of free meals.
4 years industry experience
Minimum 5 years experience.
17 years background in field.
Has 13 years old harvest.
Cumulative 6 years experience in tech.
"""

print(extract_experience(text))



import re

def get_years_float(text):
    # extracts the number from experience detected, and then return to float.
    match_number = re.search(r'(\d+(?:\.\d+)?)', text)  # Matches digits and decimals
    if match_number:
        number_str = match_number.group(1)
        number = float(number_str)
        match_qualifier = re.search(r'(year|years|month|months)', text, re.IGNORECASE)
        if match_qualifier:
            qualifier = match_qualifier.group(1).lower()
            if qualifier.startswith('month'):
                return number / 12.0
            else:
                return number # else year, return number
        else:
            return number # else, just return number.
    else:
        return None

# Example usage:
rtn = ["6+ years ...", "7-8 years ....", "3 months", "Minimum 7 years", "2 required", "no numbers here", "12 months", "2.5 years", "3.7 months required"]

for item in rtn:
    years = get_years_float(item)
    print(f"'{item}' -> {years}")





import re

def extract_salary(text):
    salary_pattern = r"(?i)(?:salary|compensation|remuneration|pay|pays)\s?(?:[:\-,])?\s?(?:is|starting|starts| starting at|starts at|is at |at|approx(?:imately)?)\s?(\$|€|£|¥)?\s?(\d+(?:,\d{3})*)(k|K)?\s?(?:(?:-|to)\s?(\$|€|£|¥)?\s?(\d+(?:,\d{3})*)(k|K)?)?\s?([A-Z]{3})?"

    matches = re.findall(salary_pattern, text)

    currency_map = {"$": "USD", "€": "EUR", "£": "GBP", "¥": "YEN"}

    extracted_salaries = []
    for match in matches:
        min_currency_symbol, min_salary, min_k, max_currency_symbol, max_salary, max_k, explicit_currency = match

        # Convert k/K notation to proper numbers
        min_salary = min_salary.replace(",", "")
        if min_k:
            min_salary = str(int(min_salary) * 1000)

        max_salary = max_salary.replace(",", "") if max_salary else None
        if max_k and max_salary:
            max_salary = str(int(max_salary) * 1000)

        # Determine currency (prefer explicit currency, otherwise infer from symbols)
        currency = currency_map.get(min_currency_symbol) or currency_map.get(max_currency_symbol) or explicit_currency

        extracted_salaries.append({
            "min_salary": min_salary,
            "max_salary": max_salary,
            "currency": currency
        })

    return extracted_salaries


# Example Job Descriptions
text = """
Salary: $145,000 - $65,000 per year.
Compensation: 250k - 70k USD annually.
Remuneration - 55,000 - 75,000 EUR.
Base salary: $40,000.
The role pays 60,000 - 80,000 GBP.
Base salary: 45000 USD per year.
Pays $78,000.
Pays ¥7,800,000 per year.
Pays €60,000 - €80,000.
Gives $98,000 - $102,000.
Expected salary for this role is $45,000 annually
Salary: 67000 USD
Renumeration is 56,000 CAD
Salary is 78000 usd
"""

for df in extract_salary(text):
    print(df)







import re
from collections import defaultdict

# Define category keywords
categories_keywords = {
    "Software Development": ["software engineer", "frontend", "backend", "programmer", "application development", "tech stack", "code", "coding", "software architecture", "agile", "scrum", "debugging", "algorithms", "microservices", "API development", "scalability", "support engineer", "developer", "fullstack", "web development", "technology", "software development", "kotlin", "object-oriented", "distributed systems", "production code", "production-grade"],
    "DevOps/SysAdmin": ["it architecture", "security architecture", "devops", "site reliability engineer", "site reliability", "sre", "cloud computing", "kubernetes", "docker", "containers", "terraform", "ansible", "aws", "azure", "google cloud", "ci/cd", "jenkins", "automation", "system administration", "linux", "monitoring", "infrastructure", "platform engineering", "load balancing", "scalability", "configuration management", "networking", "bash scripting"],
    "Customer Support": ["tickets", "contact", "customer service", "support", "helpdesk", "technical support", "client relations", "service desk", "chat", "email support", "phone support", "sla", "response time", "ticketing system", "Zendesk", "Freshdesk", "troubleshooting", "issue resolution", "customer queries", "service requests"],
    "Finance": ["month end", "quant", "quantitative analysis", "billing", "finance", "financial", "accounting", "audit", "bookkeeping", "erp", "reconciliation", "treasury", "budgeting", "tax", "cash flow", "accounts payable", "accounts receivable", "payroll", "investment", "financial reporting", "risk management", "financial modeling", "P&L", "trading", "hedge funds", "financial markets"],
    "Project Management": ["project", "project management", "pmo", "program management", "resource planning", "budget management", "stakeholder management", "roadmap", "resource management", "agile project management", "scrum master", "risk assessment", "scope management", "timeline", "milestones", "kanban", "change management"],
    "Design": ["ui design", "ux design", "graphics design", "visual design", "wireframes", "prototyping", "adobe xd", "figma", "sketch", "accessibility", "hci", "interaction design", "typography", "branding", "color theory", "mobile design", "responsive design", "illustration", "motion graphics"],
    "Product": ["product", "product management", "mvp", "product development", "roadmap", "wireframe", "a/b testing", "product discovery", "customer feedback", "market research", "user journey", "feature prioritization", "stakeholder engagement", "growth hacking", "competitive analysis", "product-market fit", "go-to-market strategy", "product launch"],
    "Marketing": ["marketing", "brand", "seo", "digital marketing", "social media", "email marketing", "content marketing", "advertising", "awareness", "growth marketing", "branding", "performance marketing", "ppc", "campaigns", "google ads", "facebook ads", "engagement", "lead generation", "conversion rate optimization"],
    "Data": ["data pipeline", "data storytelling", "research data", "data analysis", "data engineering", "machine learning", "big data", "sql", "etl", "data visualization", "business intelligence", "data mining", "predictive analytics", "statistics", "R", "data modeling", "cloud data"],
    "Writing": ["writing", "content writing", "copywriting", "editor", "publishing", "journalism", "content marketing", "blogging", "technical writing", "proofreading", "storytelling", "creative writing", "press release", "editing", "ghostwriting", "scriptwriting"],
    "Business/Legal": ["business process", "legal counsel", "jurispudence", "jurisdiction", "paralegal", "laws", "business operations", "business analysis", "strategy", "management consulting", "legal", "compliance", "contract negotiation", "M&A", "intellectual property", "corporate law", "policy drafting", "risk assessment", "corporate governance"],
    "HR": ["conduct interview", "manage employment", "ats", "employment contract", "talent hunting", "headhunter", "hr", "human resources", "recruiting", "talent acquisition", "employee engagement", "compensation analysis", "analyze compensation", "stock administrator", "benefits review", "compensation plan", "headhunting", "people management", "retention management", "employee learning", "training program", "payroll filling"],
    "Sales": ["account executive", "customer's account", "client account", "leads", "sales", "business development", "account management", "lead generation", "deals", "grow revenue", "B2B sales", "B2C sales", "client acquisition", "negotiation", "customer account", "pipeline", "CRM", "quota", "cold calling", "prospecting", "sales strategy", "closing deals", "partnerships"],
    "QA": ["quality engineer", "qa automation", "quality assurance", "manual testing", "automation testing", "selenium", "qa testing", "unit testing", "regression testing", "quality control", "software testing", "bug tracking", "test cases", "performance testing", "usability testing", "test automation"]
}

def categorize_job(description):
    description = description.lower()
    category_counts = defaultdict(int)

    # Count keyword occurrences per category
    for category, keywords in categories_keywords.items():
        for keyword in keywords:
            count = len(re.findall(rf"\b{re.escape(keyword)}\b", description, re.IGNORECASE))
            category_counts[category] += count

    # Determine the highest category
    best_category = max(category_counts, key=category_counts.get)

    return best_category, category_counts

# Example Job Description
job_description = """
We are looking for a backend engineer with experience in Kubernetes and cloud architecture. 
The role involves working closely with the engineering team to ensure site reliability. 
Strong knowledge of DevOps principles, Linux, and Docker is required.
"""

# Run categorization
final_category, category_polls = categorize_job(job_description)
print(f"🏆 Final Category: {final_category}")
print(f"📊 Polls: {dict(category_polls)}")






import re

def is_part_time(text):
    text = text.lower()
    
    # Pattern to find "part-time", "part time", "parttime"
    pattern = r"\b(part[-\s]?time)\b"
    
    matches = list(re.finditer(pattern, text))
    
    for match in matches:
        start, end = match.start(), match.end()
        
        # Get words 3 places before and after
        before = text[max(0, start - 15):start].split()[-3:]  # Last 3 words before
        after = text[end:end + 15].split()[:3]  # First 3 words after
        
        context = before + after
        
        # If "not" or "n't" is in the context, it's negated
        if any(word in context for word in ["not", "n't", "isn't", "wasn't", "doesn't", "won't", "cannot", "no"]):
            return "No"
    
    return "Yes" if matches else "No"

# ✅ Example Usage
job_description_1 = "This role is a part-time position with flexible hours."
job_description_2 = "We are not hiring for part-time jobs currently."
job_description_3 = "This isn't a part time offer, at the moment."
job_description_4 = "No, it's a part time offer, at the moment."
job_description_5 = "Talk other words are so many to talk here, test it!"


print(is_part_time(job_description_1))  # Yes
print(is_part_time(job_description_2))  # No
print(is_part_time(job_description_3))  # No
print(is_part_time(job_description_4))  # No
print(is_part_time(job_description_5))  # No









import re

def check_work_authorization(text):
    text = text.lower()

    # Sponsorship Terms → If found, return YES
    sponsor_terms = [
        "visa sponsorship available", "h1b sponsorship provided",
        "employer will sponsor work visa", "we support visa applications",
        "relocation and visa assistance", "work authorization sponsorship available",
        "sponsorship for eligible candidates", "we assist with work permits"
    ]
    
    # Neutral Work Authorization Terms → Need Negation Check
    neutral_terms = ["work permit", "work authorization", "employment visa", "work visa", "employment authorization"]

    # Negation Words (No Sponsorship)
    negations = ["no", "n't", "not", "does not", "is not", "cannot", "won't", "without", "must", "required", "ineligible", "compulsory", "mandatory", "has to", "needs to"]

    # Step 1: Check Sponsorship Terms
    for term in sponsor_terms:
        if term in text:
            return "Yes"

    # Step 2: Check Neutral Terms + Negation
    for term in neutral_terms:
        match = re.search(rf"(.{{0,36}}{term}.{{0,20}})", text)  # ±20 chars for context
        if match:
            context = match.group(1)
            if any(neg in context for neg in negations):  
                return "No"  # Negation found
            return "Yes"  # No negation, so assume sponsorship is available

    # Step 3: If no sponsorship or neutral terms found → Default to "No"
    return "No"

# ✅ Example Usage
job_desc_1 = "Visa sponsorship available for the right candidate."
job_desc_2 = "We do not provide work visa sponsorship."
job_desc_3 = "Work authorization required. No visa sponsorship."
job_desc_4 = "Candidates must have a valid work permit."
job_desc_5 = "Employment visa is not provided."
job_desc_6 = "must have legal and unexpired work authorization."
job_desc_7 = "Legal paperworks and employment authorization processed."

print(check_work_authorization(job_desc_1))  # Yes
print(check_work_authorization(job_desc_2))  # No
print(check_work_authorization(job_desc_3))  # No
print(check_work_authorization(job_desc_4))  # Yes (No negation)
print(check_work_authorization(job_desc_5))  # No (Negation found)
print(check_work_authorization(job_desc_6))  # Yes (No negation)
print(check_work_authorization(job_desc_7))  # Yes (No negation)








import re

def extract_company_name(text):
    """Extracts company name based on common patterns without extra text."""
    
    stop_words = r"\b(?:we|is|for|since|our|the|with|at|help|an|are|was|us)\b"  # Stopwords list

    company_patterns = [
        rf"(?i)\bAbout(?:\s+Us[.\s])?\s+(?!{stop_words}\b)([A-Z][a-zA-Z0-9&\s]+?)(?=\s+{stop_words}|\s*\.)",
        
        # "At [Company Name], we..."
        rf"(?i)\bAt\s+([A-Z][a-zA-Z0-9&\s]+)(?=\s*,?\s+we\b)",
        
        # "[Company Name] is an equal opportunity employer"
        rf"(?i)\b([A-Z][a-zA-Z0-9&\s]+)(?=\s+is\s+an\s+equal\s+opportunity\s+employer)",

        # General: "[Company Name] is ..."
        #rf"(?i)\b([A-Z][a-zA-Z0-9&\s]+)(?=\s+is\s+\b)" # Company Name is, Our team is. 
    ]

    for pattern in company_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip()

    return None  # No match found





import re

def extract_job_title(text):
    """Extracts job title from common job description patterns."""
    
    title_patterns = [
        r"(?i)We\s+are\s+seeking\s+(?:an?\s+)?([A-Z][a-zA-Z\s\-]+?)\b\s+to\s+join\s+our\s+team",
        r"(?i)The\s+([A-Z][a-zA-Z\s\-]+?)\s+(?:role|position|person)\b",
        r"(?i)Looking\s+for\s+(?:an?\s+experienced|motivated|skilled\s+)?([A-Z][a-zA-Z\s\-]+?)(?:to|with|located|in|within)\b",
        r"(?i)Looking\s+for\s+(?:a?\s+talented|skilled\s+)?([A-Z][a-zA-Z\s\-]+?)(?:to|with|located|in|within)\b",
        r"(?i)Seeking\s+(?:f?o?r?a?\s+talented\s+)?([A-Z][a-zA-Z\s\-]+?)(?:to|with|located|in|within)\b",
        r"(?i)Seeking\s+(?:f?o?r?a?n?\s+experienced\s+)?([A-Z][a-zA-Z\s\-]+?)(?:to|with|located|in|within)\b",
        r"(?i)Looking\s+for\s+(?:an?\s+)?([A-Z][a-zA-Z\s\-]+?)(?:to|with|located|in|within)\b"
    ]

    for pattern in title_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip()

    return None  # No match found


job_desc_1 = "Alphabet is an equal opportunity employer. We are seeking a Senior Accountant to join our team. Hiring in San Francisco, USA."
job_desc_2 = "The Software Engineer role will involve backend development."
job_desc_3 = "Looking for an experienced Marketing Associate to drive brand awareness."

print("ext1:", extract_job_title(job_desc_1))  # ✅ "Senior Accountant"
print("ext2:", extract_job_title(job_desc_2))  # ✅ "Software Engineer"
print("ext3:", extract_job_title(job_desc_3))  # ✅ "Marketing Associate"







def extract_location(text):
    """Extracts job location by removing prepositions like 'Remote in' or 'Hiring in'."""
    
    location_patterns = [
        r"(?i)(?:Hiring\s+in\s+|Hiring\s+remotely\s+in\s+|This\s+job\s+is\s+open\s+to\s+anyone\s+in\s+|"
        r"Remotely\s+anywhere\s+i?n?\s+|Locations?:?-?\s+|Remote\s+anywhere\s+i?n?-?:?\s+|"
        r"Remote\s+in\s+|Open\s+to\s+candidates\s+anywhere\s+in\s+|"
        r"Open\s+to\s+applicants\s+anywhere\s+in\s+)([A-Z][a-zA-Z\s,]+)",
        r"(?i)([A-Z][a-zA-Z\s,]+)\s+(?:Hiring|Now Hiring)"  # Header-style location
    ]

    for pattern in location_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip()

    return None  # No match found


# ✅ Example Job Descriptions
job_desc_1 = """Alphabet is an equal opportunity employer.
We are seeking a Senior Accountant to join our team.
Hiring in San Francisco, USA."""

job_desc_2 = """At OpenAI, we build cutting-edge AI systems.
The Machine Learning Engineer role would be responsible for AI model deployment.
Remote anywhere in the United States."""

job_desc_3 = """About the Google
.The Cloud Security Engineer position would be involved in risk mitigation strategies.
Location in Germany, Russia and Tonga. Over tinr"""

job_desc_4 = """Tesla is hiring!
Looking for an experienced Software Engineer to join our growing team.
Hiring remotely anywhere in Berlin, Germany."""



print(extract_location(job_desc_1))      # San Francisco, USA


print(extract_location(job_desc_2))      # United States ✅ (Fixed!)


print(extract_location(job_desc_3))      # Germany ✅ (Fixed!)


print(extract_location(job_desc_4))      # Berlin, Germany

#UAE = Unit... , UK, = United kingdom, US = United states, USA = United states, HK = Hong Kong.
# For words in options, "Anywhere in the world", "International", "Internationally", means, anywhere option, if in location detected, then add its code to array. Order of preference, anywhere, region, continent, country. For China in options, if china in location, code added to array.








#What details are needed:
#••Company name ✓
#••Image src to download
#••Position title ✓
#••Location ✓
#••Salary (min, max, currency). ✓ ((...teamtailor has an application ld. Ha!!))
#••Category ✓
#••Work Authorization ✓
#••Part-time or not ✓
#••Job description
#••Experience required.✓

