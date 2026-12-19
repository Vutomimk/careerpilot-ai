$ErrorActionPreference = "Stop"

$BaseUrl = "http://127.0.0.1:8000"
$Headers = $null

function Invoke-Api {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [ValidateSet("GET", "POST")][string]$Method = "GET",
        $Body = $null
    )

    $params = @{
        Uri = "$BaseUrl$Path"
        Method = $Method
        Headers = $Headers
        ErrorAction = "Stop"
    }

    if ($null -ne $Body) {
        $params.ContentType = "application/json"
        $params.Body = $Body | ConvertTo-Json -Depth 10
    }

    Invoke-RestMethod @params
}

function Add-DemoJob {
    param(
        [string]$Title,
        [string]$Company,
        [string]$Location,
        [string]$Skills,
        [string]$Qualification,
        [string]$Experience,
        [int]$SalaryMin,
        [int]$SalaryMax
    )

    $script:DemoJobs += [PSCustomObject]@{
        title = $Title
        company = "CareerPilot Demo - $Company"
        location = $Location
        employment_type = "Full-time"
        description = "FICTIONAL SAMPLE VACANCY - CareerPilot AI demonstration data. This is not a live job advertisement. The role of $Title involves practical duties, teamwork, documentation, problem-solving and professional development. This sample is provided only to demonstrate job searching, CV matching and application tracking inside CareerPilot AI."
        required_skills = @($Skills -split "," | ForEach-Object { $_.Trim() })
        qualification_requirements = $Qualification
        experience_requirements = $Experience
        salary_min = $SalaryMin
        salary_max = $SalaryMax
        currency = "ZAR"
    }
}

Write-Host "`n========== CAREERPILOT DEMO DATA SEED ==========" -ForegroundColor Cyan
Write-Host "API: $BaseUrl"

try {
    $health = Invoke-RestMethod -Uri "$BaseUrl/api/v1/health" -Method Get
    Write-Host "API status: $($health.status)" -ForegroundColor Green
}
catch {
    Write-Host "The CareerPilot API is not responding. Start the backend first." -ForegroundColor Red
    exit 1
}

$email = Read-Host "Enter your CareerPilot account email"
$securePassword = Read-Host "Enter your CareerPilot password" -AsSecureString
$credential = New-Object System.Management.Automation.PSCredential($email, $securePassword)
$plainPassword = $credential.GetNetworkCredential().Password

try {
    $form = "username=$([uri]::EscapeDataString($email))&password=$([uri]::EscapeDataString($plainPassword))"

    $login = Invoke-RestMethod `
        -Uri "$BaseUrl/api/v1/auth/login" `
        -Method Post `
        -ContentType "application/x-www-form-urlencoded" `
        -Body $form

    $token = $login.access_token

    if ([string]::IsNullOrWhiteSpace($token)) {
        throw "Login did not return an access token."
    }
}
catch {
    $plainPassword = $null
    Write-Host "Login failed. Check your email and password." -ForegroundColor Red
    Write-Host $_.Exception.Message
    exit 1
}

$plainPassword = $null
$credential = $null
$securePassword = $null

$Headers = @{
    Authorization = "Bearer $token"
}

$token = $null

try {
    $cvs = @(Invoke-Api -Path "/api/v1/cvs")
    $existingJobs = @(Invoke-Api -Path "/api/v1/jobs")
    $existingApplications = @(Invoke-Api -Path "/api/v1/applications")
}
catch {
    Write-Host "Could not retrieve your existing CareerPilot data." -ForegroundColor Red
    Write-Host $_.Exception.Message
    exit 1
}

if ($cvs.Count -eq 0) {
    Write-Host "No uploaded CV was found. Upload a CV before running this script." -ForegroundColor Yellow
    exit 1
}

$cv = $cvs | Sort-Object { [datetime]$_.created_at } -Descending | Select-Object -First 1

Write-Host "`nLatest CV selected: $($cv.original_filename)" -ForegroundColor Green
Write-Host "Existing jobs: $($existingJobs.Count)"
Write-Host "Existing applications: $($existingApplications.Count)"

$script:DemoJobs = @()

# SOFTWARE DEVELOPMENT
Add-DemoJob "Junior Software Developer - Python" "TechNova SA" "Johannesburg" "Python,SQL,Git,REST APIs, debugging" "Diploma or degree in Computer Science, IT or Software Development" "Some programming experience through work, projects or training" 180000 300000
Add-DemoJob "Graduate Full Stack Developer" "BrightPath Digital" "Pretoria" "JavaScript,TypeScript,React,Python,Git,HTML,CSS" "Diploma or degree in IT, Computer Science or related field" "Graduate or entry-level experience; portfolio projects are welcome" 180000 320000
Add-DemoJob "Junior Frontend Developer" "PixelWorks" "Cape Town" "JavaScript,TypeScript,React,HTML,CSS,Git" "Diploma or degree in Software Development or related field" "Experience building responsive web interfaces" 200000 360000
Add-DemoJob "Junior Backend Developer" "CloudBridge Systems" "Johannesburg" "Python,FastAPI,SQL,REST APIs,Git,PostgreSQL" "Diploma or degree in IT or Computer Science" "Experience with backend projects or API development" 220000 380000
Add-DemoJob "C# .NET Developer" "SilverOak Technologies" "Pretoria" "C#,ASP.NET,.NET,SQL Server,Git,REST APIs" "Diploma or degree in Computer Systems, IT or Software Engineering" "Some experience with C# or .NET development" 240000 420000
Add-DemoJob "Junior Java Developer" "CodeHarbour" "Durban" "Java,Spring Boot,SQL,Git,REST APIs" "Diploma or degree in Computer Science or Software Development" "Academic or personal Java development projects" 220000 380000
Add-DemoJob "Web Developer" "WebNest Studio" "Remote - South Africa" "HTML,CSS,JavaScript,PHP,SQL,Git" "Diploma or certificate in Web Development or IT" "Experience creating and maintaining websites" 180000 330000
Add-DemoJob "Software QA Automation Trainee" "QualityFirst Labs" "Cape Town" "Python,JavaScript,software testing,Git,automation" "Diploma or degree in IT, Software Development or related field" "Testing coursework or practical software projects" 180000 300000

# DATA AND BUSINESS ANALYSIS
Add-DemoJob "Junior Data Analyst" "InsightPoint Analytics" "Johannesburg" "SQL,Excel,Python,data analysis,Power BI" "Diploma or degree in IT, Statistics, Mathematics or Data Analytics" "Experience analysing datasets through work or projects" 200000 360000
Add-DemoJob "Business Intelligence Analyst" "DataVista SA" "Cape Town" "SQL,Power BI,Excel,data visualisation,reporting" "Diploma or degree in Information Systems, IT or Analytics" "Experience preparing reports and dashboards" 260000 440000
Add-DemoJob "Junior Business Analyst" "ProcessEdge Consulting" "Pretoria" "business analysis,requirements gathering,documentation,Excel,SQL" "Diploma or degree in Business Analysis, IT or Information Systems" "Experience documenting processes or requirements" 220000 380000
Add-DemoJob "IT Business Analyst" "NexaCore Solutions" "Johannesburg" "business analysis,SQL,Agile,requirements gathering,process mapping" "Diploma or degree in IT, Business Analysis or Information Systems" "Experience working with business and technical stakeholders" 300000 520000
Add-DemoJob "Junior Systems Analyst" "SystemsLink" "Bloemfontein" "systems analysis,SQL,documentation,problem-solving,Excel" "Diploma or degree in Information Systems or Computer Science" "Some systems analysis or application support experience" 220000 380000
Add-DemoJob "Data Capturer and Reporting Assistant" "AccuData Services" "Polokwane" "Excel,data entry,reporting,attention to detail,SQL" "Matric; IT or data-related qualification advantageous" "Accurate data capturing and basic reporting experience" 120000 210000
Add-DemoJob "ICT Project Coordinator" "ProjectSphere" "Mbombela" "project coordination,Excel,documentation,communication,Agile" "Diploma in IT, Project Management or Business Administration" "Experience coordinating tasks, schedules or project records" 220000 360000

# IT SUPPORT AND SYSTEMS
Add-DemoJob "IT Support Technician" "HelpDesk Pro" "Johannesburg" "Windows 11,hardware troubleshooting,networking,customer support,Microsoft 365" "Diploma or certificate in IT Support or Computer Systems" "Experience troubleshooting computers and user issues" 150000 260000
Add-DemoJob "Desktop Support Technician" "OfficeTech Services" "Pretoria" "Windows,hardware,software installation,Active Directory,Microsoft 365" "IT support certificate or diploma" "Desktop support or computer repair experience" 160000 280000
Add-DemoJob "Service Desk Analyst" "SupportSphere" "Cape Town" "ITIL,customer service,Windows,troubleshooting,ticketing" "IT qualification or relevant technical support training" "Experience handling support requests and service tickets" 180000 300000
Add-DemoJob "Systems Administrator" "CoreInfra SA" "Durban" "Windows Server,Linux,networking,Active Directory,backup" "Diploma or degree in IT or Systems Administration" "Experience supporting servers and business systems" 260000 440000
Add-DemoJob "Technical Support Engineer" "DeviceWorks" "Remote - South Africa" "troubleshooting,networking,Windows,SQL,customer support" "Diploma in IT, Computer Systems or related field" "Experience resolving technical issues for users or clients" 220000 380000
Add-DemoJob "Application Support Analyst" "AppCare Solutions" "Johannesburg" "SQL,application support,debugging,Windows,documentation" "Diploma or degree in IT or Information Systems" "Experience supporting business applications" 240000 400000
Add-DemoJob "ERP Support Consultant" "EnterpriseFlow" "Pretoria" "ERP,SQL,requirements gathering,application support,Excel" "Diploma or degree in IT, Business Systems or related field" "Experience supporting enterprise or business software" 260000 450000
Add-DemoJob "Cloud Support Associate" "CloudSpring Africa" "Remote - South Africa" "cloud computing,Linux,networking,Python, troubleshooting" "Diploma or degree in IT, Networking or Computer Science" "Entry-level cloud or systems support experience" 240000 420000

# NETWORKING AND CYBERSECURITY
Add-DemoJob "Junior Network Technician" "NetPath Technologies" "Polokwane" "TCP/IP,DNS,DHCP,LAN,network troubleshooting" "Diploma or certificate in Networking or IT" "Practical networking labs or entry-level support experience" 160000 280000
Add-DemoJob "Network Administrator" "ConnectIT Group" "Johannesburg" "TCP/IP,Cisco,firewalls,DNS,DHCP,network monitoring" "Diploma or degree in Networking or IT" "Experience maintaining business networks" 260000 440000
Add-DemoJob "Cybersecurity Analyst Intern" "SecureWave" "Cape Town" "cybersecurity,networking,Linux,security monitoring,Python" "Diploma or degree in Cybersecurity, IT or Computer Science" "Entry-level security labs, coursework or practical projects" 180000 300000
Add-DemoJob "SOC Analyst - Entry Level" "ShieldPoint Security" "Pretoria" "SIEM,cybersecurity,networking,Linux,incident response" "Diploma or degree in IT, Cybersecurity or Networking" "Basic security monitoring or lab experience" 220000 360000

# DATABASE AND TESTING
Add-DemoJob "Junior Database Administrator" "DataCore Systems" "Johannesburg" "SQL Server,PostgreSQL,SQL,backup,database administration" "Diploma or degree in IT, Database Systems or Computer Science" "Experience writing SQL queries and working with databases" 220000 380000
Add-DemoJob "SQL Developer" "QueryWorks" "Cape Town" "SQL,SQL Server,PostgreSQL,database design,query optimisation" "Diploma or degree in IT or Database Development" "Experience developing queries, reports or database objects" 240000 420000
Add-DemoJob "QA Software Tester" "TestBench Africa" "Durban" "software testing,test cases,bug reporting,Agile,SQL" "Diploma or degree in IT or Software Development" "Experience testing applications through coursework or projects" 190000 330000

Write-Host "`nPrepared fictional vacancies: $($DemoJobs.Count)" -ForegroundColor Cyan

Write-Host "`nThis will add fictional demo records to your CareerPilot account." -ForegroundColor Yellow
Write-Host "Existing jobs, CVs and applications will not be overwritten."
$confirmation = Read-Host "Type SEED to continue"

if ($confirmation -cne "SEED") {
    Write-Host "Cancelled. No database records were changed." -ForegroundColor Yellow
    exit 0
}

# Find existing demo jobs so reruns do not create duplicates.
$demoJobsForMatches = @()
$jobsCreated = 0
$jobsSkipped = 0
$jobsFailed = 0

foreach ($demo in $DemoJobs) {
    $existing = $existingJobs | Where-Object {
        $_.title -eq $demo.title -and $_.company -eq $demo.company
    } | Select-Object -First 1

    if ($null -ne $existing) {
        $demoJobsForMatches += $existing
        $jobsSkipped++
        continue
    }

    try {
        $created = Invoke-Api -Path "/api/v1/jobs" -Method POST -Body $demo
        $demoJobsForMatches += $created
        $jobsCreated++
        Write-Host "Added: $($demo.title)" -ForegroundColor Green
    }
    catch {
        $jobsFailed++
        Write-Host "Could not add $($demo.title): $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Calculate or refresh matches against the latest CV.
$matchesSucceeded = 0
$matchesFailed = 0

foreach ($job in $demoJobsForMatches) {
    try {
        $matchBody = @{
            job_id = $job.id
            cv_document_id = $cv.id
        }

        Invoke-Api -Path "/api/v1/matches" -Method POST -Body $matchBody | Out-Null
        $matchesSucceeded++
    }
    catch {
        $matchesFailed++
        Write-Host "Match failed for $($job.title): $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Create up to ten clearly labelled demo applications.
$applicationsCreated = 0
$applicationsSkipped = 0
$applicationsFailed = 0
$applicationJobs = @($demoJobsForMatches | Select-Object -First 10)

foreach ($job in $applicationJobs) {
    $alreadyExists = $existingApplications | Where-Object {
        $_.job_id -eq $job.id
    } | Select-Object -First 1

    if ($null -ne $alreadyExists) {
        $applicationsSkipped++
        continue
    }

    try {
        $applicationBody = @{
            job_id = $job.id
            status = "Saved"
            source = "CareerPilot demo data"
            notes = "DEMO RECORD ONLY - fictional vacancy; no real application has been submitted."
        }

        Invoke-Api -Path "/api/v1/applications" -Method POST -Body $applicationBody | Out-Null
        $applicationsCreated++
    }
    catch {
        $applicationsFailed++
        Write-Host "Application record failed for $($job.title): $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host "`n========== SEEDING REPORT ==========" -ForegroundColor Cyan
Write-Host "CV used:                 $($cv.original_filename)"
Write-Host "Fictional jobs prepared: $($DemoJobs.Count)"
Write-Host "Jobs created:            $jobsCreated" -ForegroundColor Green
Write-Host "Jobs skipped:            $jobsSkipped" -ForegroundColor Yellow
Write-Host "Jobs failed:             $jobsFailed" -ForegroundColor Red
Write-Host "Matches processed:       $matchesSucceeded" -ForegroundColor Green
Write-Host "Matches failed:          $matchesFailed" -ForegroundColor Red
Write-Host "Demo applications added: $applicationsCreated" -ForegroundColor Green
Write-Host "Applications skipped:    $applicationsSkipped" -ForegroundColor Yellow
Write-Host "Applications failed:     $applicationsFailed" -ForegroundColor Red
Write-Host "`nAll added vacancies are fictional demonstration records." -ForegroundColor Cyan
Write-Host "No real job applications were submitted."
