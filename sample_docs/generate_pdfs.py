"""Generate 5 sample PDF documents for Tata Steel Limited demo."""
import fitz  # PyMuPDF
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))


def create_pdf(filename: str, pages: list[dict]):
    """Create a PDF with given pages. Each page has 'title' and 'content'."""
    doc = fitz.open()
    for page_data in pages:
        page = doc.new_page(width=595, height=842)  # A4
        # Header band
        rect = fitz.Rect(0, 0, 595, 60)
        page.draw_rect(rect, color=(0.1, 0.2, 0.5), fill=(0.1, 0.2, 0.5))
        page.insert_text((40, 40), page_data["title"], fontsize=16, color=(1, 1, 1), fontname="helv")
        # Body
        y = 80
        for line in page_data["content"].split("\n"):
            if y > 800:
                page = doc.new_page(width=595, height=842)
                y = 40
            fontsize = 10
            bold = False
            if line.startswith("##"):
                line = line.replace("## ", "")
                fontsize = 12
                bold = True
                y += 6
            elif line.startswith("---"):
                page.draw_line((40, y), (555, y), color=(0.7, 0.7, 0.7))
                y += 10
                continue
            fontname = "helv" if not bold else "helv"
            page.insert_text((40, y), line, fontsize=fontsize, fontname=fontname, color=(0.1, 0.1, 0.1))
            y += 16
    path = os.path.join(OUTPUT_DIR, filename)
    doc.save(path)
    doc.close()
    print(f"Created: {path}")


# === 1. ALM (Asset Liability Management) ===
def gen_alm():
    content_p1 = """## Tata Steel Limited
## Asset Liability Management (ALM) Statement
## As on 31st March 2025

---
## Reporting Entity Details
Company Name:           Tata Steel Limited
CIN:                    L27100MH1907PLC000260
Reporting Date:         31-Mar-2025
Period:                 FY 2024-25
Prepared By:            Treasury & Risk Management Division

---
## Maturity Profile of Assets and Liabilities (INR Crores)

Maturity Bucket            Assets        Liabilities     Gap          Cumulative Gap
------------------------------------------------------------------------------------------
1 day                      2,450.00      3,120.00       -670.00       -670.00
2-7 days                   3,800.00      2,950.00        850.00        180.00
8-14 days                  1,920.00      1,450.00        470.00        650.00
15-28 days                 4,100.00      3,800.00        300.00        950.00
29 days - 3 months        12,500.00     11,200.00      1,300.00      2,250.00
3-6 months                 8,750.00      7,600.00      1,150.00      3,400.00
6 months - 1 year         15,200.00     14,100.00      1,100.00      4,500.00
1-3 years                 28,400.00     25,600.00      2,800.00      7,300.00
3-5 years                 22,100.00     18,900.00      3,200.00     10,500.00
Over 5 years              45,800.00     32,400.00     13,400.00     23,900.00
------------------------------------------------------------------------------------------
TOTAL                    145,020.00    121,120.00     23,900.00

---
## Key ALM Ratios
Total Assets:                    1,45,020 Crores
Total Liabilities:               1,21,120 Crores
Net Gap:                          23,900 Crores
Gap to Total Assets Ratio:        16.48%
Short-term Gap (< 1 year):        4,500 Crores
Long-term Gap (> 1 year):        19,400 Crores"""

    content_p2 = """## Interest Rate Sensitivity Analysis

Rate Shift        Impact on NII (Crores)    Impact on Economic Value (Crores)
------------------------------------------------------------------------------------
+100 bps           -320.00                   -1,450.00
+200 bps           -645.00                   -2,920.00
-100 bps            310.00                    1,380.00
-200 bps            615.00                    2,710.00

---
## Liquidity Coverage Ratio (LCR)
High Quality Liquid Assets (HQLA):     18,500 Crores
Total Net Cash Outflows (30 days):     12,200 Crores
Liquidity Coverage Ratio:              151.64%

---
## Currency-wise ALM Position (INR Crores Equivalent)
Currency       Assets        Liabilities     Net Position
-----------------------------------------------------------
INR           1,12,500.00    95,800.00       16,700.00
USD            22,400.00     18,200.00        4,200.00
EUR             6,120.00      4,500.00        1,620.00
GBP             4,000.00      2,620.00        1,380.00
-----------------------------------------------------------
Total        1,45,020.00   1,21,120.00       23,900.00

---
Certified that the above statement is prepared as per RBI/SEBI guidelines.

Authorized Signatory: Mr. Koushik Chatterjee (CFO)
Date: 15-Apr-2025"""

    create_pdf("tata_steel_alm_2025.pdf", [
        {"title": "Tata Steel Limited — ALM Statement FY2025", "content": content_p1},
        {"title": "Tata Steel Limited — ALM Statement (contd.)", "content": content_p2},
    ])


# === 2. SHAREHOLDING PATTERN ===
def gen_shareholding():
    content_p1 = """## Tata Steel Limited
## Shareholding Pattern
## Quarter Ending: 31st March 2025

---
## Company Information
CIN:                    L27100MH1907PLC000260
BSE Code:               500470
NSE Symbol:             TATASTEEL
ISIN:                   INE081A01020
Face Value:             Rs. 1/-
Total Shares:           1,21,47,16,214 (121.47 Crores)

---
## Category-wise Shareholding Summary

Category                                  No. of Shares      % of Total
---------------------------------------------------------------------------
(A) Promoter & Promoter Group
    Tata Sons Private Limited             40,28,53,412       33.17%
    Other Promoter Entities                1,82,45,000        1.50%
    Total Promoter Holding               42,11,00,000       34.67%

(B) Public Shareholding
  (B1) Institutions
    Mutual Funds                          12,45,80,000       10.25%
    Foreign Institutional Investors       28,92,40,000       23.81%
    Domestic Institutional Investors       8,65,20,000        7.12%
    Insurance Companies                    6,42,30,000        5.29%
    Banks / Financial Institutions         1,20,50,000        0.99%
    Total Institutional                   57,66,20,000       47.47%

  (B2) Non-Institutions
    Individual (up to Rs. 2 Lakh)         12,84,50,000       10.57%
    Individual (above Rs. 2 Lakh)          3,42,80,000        2.82%
    NRIs / OCBs                            2,15,66,214        1.78%
    HUFs                                     85,00,000        0.70%
    Bodies Corporate                       1,92,00,000        1.58%
    Trusts                                   50,00,000        0.41%
    Total Non-Institutional               21,69,96,214       17.86%

---------------------------------------------------------------------------
GRAND TOTAL                             1,21,47,16,214      100.00%"""

    content_p2 = """## Promoter Pledge Details
Total Promoter Shares:          42,11,00,000
Shares Pledged/Encumbered:       0
Pledge as % of Promoter Holding: 0.00%
Pledge as % of Total Capital:    0.00%

---
## Top 10 Public Shareholders

Sl.  Name                                      Shares          % Holding
---------------------------------------------------------------------------
1    Life Insurance Corporation of India       5,82,40,000      4.79%
2    SBI Mutual Fund                           3,45,20,000      2.84%
3    Vanguard Group Inc                        2,98,50,000      2.46%
4    BlackRock Inc                             2,65,30,000      2.18%
5    HDFC Mutual Fund                          2,42,10,000      1.99%
6    Government of Singapore                   2,18,60,000      1.80%
7    ICICI Prudential Mutual Fund              1,95,40,000      1.61%
8    Norges Bank (Norway Sovereign Fund)       1,72,80,000      1.42%
9    Axis Mutual Fund                          1,58,20,000      1.30%
10   Kotak Mutual Fund                         1,42,60,000      1.17%

---
## Change in Shareholding (vs Previous Quarter)
Category                    Q3 FY25      Q4 FY25      Change
--------------------------------------------------------------
Promoter                    34.67%       34.67%        0.00%
FII                         23.12%       23.81%       +0.69%
DII                          6.85%        7.12%       +0.27%
Mutual Funds                 9.98%       10.25%       +0.27%
Public / Others             25.38%       24.15%       -1.23%

---
This filing is compliant with SEBI (LODR) Regulations, 2015.
Filed with BSE and NSE on: 21-Apr-2025
Company Secretary: Mr. Parvatheesam Kanchinadham"""

    create_pdf("tata_steel_shareholding_q4_2025.pdf", [
        {"title": "Tata Steel — Shareholding Pattern Q4 FY2025", "content": content_p1},
        {"title": "Tata Steel — Shareholding Pattern (contd.)", "content": content_p2},
    ])


# === 3. BORROWING PROFILE ===
def gen_borrowing():
    content_p1 = """## Tata Steel Limited
## Borrowing Profile & Debt Schedule
## As on 31st March 2025

---
## Summary of Borrowings (INR Crores)

Particulars                              Amount
-------------------------------------------------
Long-Term Borrowings                    52,400.00
Short-Term Borrowings                   18,600.00
Current Maturities of Long-Term Debt     8,200.00
-------------------------------------------------
Total Borrowings                        79,200.00

---
## Facility-wise Breakup

Facility                Lender               Amount    Rate     Maturity     Security
------------------------------------------------------------------------------------------
Term Loan - I           SBI Consortium       12,500    8.25%    Mar-2028     First charge on fixed assets
Term Loan - II          HDFC Bank             8,000    8.50%    Sep-2027     Pari passu charge
ECB - USD 500M          JP Morgan             4,200    SOFR+    Jun-2029     Corporate guarantee
                                                       1.80%
NCD Series A            Public Issue          6,000    8.10%    Dec-2026     Unsecured
NCD Series B            Private Placement     4,500    8.35%    Mar-2028     Unsecured
NCD Series C            Private Placement     3,200    8.60%    Jun-2030     Unsecured
Working Capital         SBI / Axis / ICICI   12,000    8.75%    Revolving    Hypothecation of inventory
                                                                             & receivables
Commercial Paper        Various               6,600    7.45%    90 days      Unsecured
FCNR Loan               Citibank              3,800    SOFR+    Dec-2026     Corporate guarantee
                                                       1.50%
Buyers Credit           Standard Chartered    2,400    SOFR+    180 days     Letter of Credit backed
                                                       0.90%
Debentures (Pvt)        LIC / ICICI Pru       5,000    8.45%    Mar-2029     Unsecured
Term Loan - III         Bank of Baroda        4,500    8.30%    Jun-2027     Second charge on assets
Other Facilities        Multiple              6,500    Various  Various      Various
------------------------------------------------------------------------------------------
TOTAL                                        79,200"""

    content_p2 = """## Weighted Average Cost of Borrowing
Domestic Borrowings:         8.38% per annum
Foreign Currency Borrowings: SOFR + 1.40% (effective ~6.80%)
Blended Weighted Average:    8.12% per annum

---
## Debt Maturity Profile (INR Crores)

Year               Amount Due        Cumulative
---------------------------------------------------
FY 2025-26         18,600.00         18,600.00
FY 2026-27         16,200.00         34,800.00
FY 2027-28         15,800.00         50,600.00
FY 2028-29         12,400.00         63,000.00
FY 2029-30          8,200.00         71,200.00
Beyond FY 2030      8,000.00         79,200.00
---------------------------------------------------
Total              79,200.00

---
## Credit Ratings (as on 31-Mar-2025)

Agency             Long-Term     Short-Term    Outlook
---------------------------------------------------------
CRISIL              AA+            A1+         Stable
ICRA                AA+            A1+         Stable
India Ratings       AA+            A1+         Stable
Moody's             Ba2             -          Positive
S&P                 BB+             -          Stable

---
## Debt Covenants Compliance

Covenant                    Threshold    Actual     Status
-------------------------------------------------------------
Debt/Equity                 < 2.0x       1.12x      Compliant
Interest Coverage Ratio     > 2.5x       5.84x      Compliant
Debt/EBITDA                 < 4.0x       2.45x      Compliant
Current Ratio               > 1.0x       1.18x      Compliant
Tangible Net Worth          > 40,000 Cr  70,800 Cr  Compliant

---
Prepared by: Corporate Finance Division
Approved by: Mr. Koushik Chatterjee, Executive Director & CFO
Date: 15-Apr-2025"""

    create_pdf("tata_steel_borrowing_profile_2025.pdf", [
        {"title": "Tata Steel — Borrowing Profile FY2025", "content": content_p1},
        {"title": "Tata Steel — Borrowing Profile (contd.)", "content": content_p2},
    ])


# === 4. ANNUAL REPORT (Financial Statements) ===
def gen_annual_report():
    p1 = """## Tata Steel Limited
## Audited Financial Statements
## For the Financial Year ended 31st March 2025

---
## Statement of Profit and Loss (INR Crores)

Particulars                              FY 2024-25      FY 2023-24
-----------------------------------------------------------------------
Revenue from Operations                 2,32,500.00     2,18,400.00
Other Income                              3,850.00        3,200.00
-----------------------------------------------------------------------
Total Income                            2,36,350.00     2,21,600.00

Expenses:
  Cost of Materials Consumed            1,28,400.00     1,22,800.00
  Employee Benefits Expense               18,200.00       16,900.00
  Finance Costs                            6,450.00        7,200.00
  Depreciation & Amortisation             12,800.00       11,600.00
  Other Expenses                          38,500.00       35,400.00
-----------------------------------------------------------------------
Total Expenses                          2,04,350.00     1,93,900.00

Profit Before Exceptional Items           32,000.00       27,700.00
Exceptional Items (net)                   -1,200.00          800.00
-----------------------------------------------------------------------
Profit Before Tax                         30,800.00       28,500.00
Tax Expense                                7,700.00        7,125.00
-----------------------------------------------------------------------
Profit After Tax (PAT)                    23,100.00       21,375.00
Other Comprehensive Income                 1,250.00          -420.00
-----------------------------------------------------------------------
Total Comprehensive Income                24,350.00       20,955.00

Earnings Per Share (Rs.)
  Basic                                      19.02           17.59
  Diluted                                    18.95           17.52"""

    p2 = """## Balance Sheet as at 31st March 2025 (INR Crores)

ASSETS                                  31-Mar-2025     31-Mar-2024
-----------------------------------------------------------------------
Non-Current Assets
  Property, Plant & Equipment             98,500.00       92,400.00
  Capital Work-in-Progress                 8,200.00       12,500.00
  Goodwill                                12,400.00       12,400.00
  Other Intangible Assets                  3,800.00        3,500.00
  Investments                              8,600.00        7,200.00
  Other Non-Current Assets                 6,500.00        5,800.00
-----------------------------------------------------------------------
Total Non-Current Assets                1,38,000.00     1,33,800.00

Current Assets
  Inventories                             28,400.00       26,200.00
  Trade Receivables                       14,200.00       12,800.00
  Cash & Cash Equivalents                  8,500.00        6,200.00
  Bank Balances (other)                    2,800.00        2,400.00
  Other Current Assets                     9,100.00        8,200.00
-----------------------------------------------------------------------
Total Current Assets                      63,000.00       55,800.00
-----------------------------------------------------------------------
TOTAL ASSETS                            2,01,000.00     1,89,600.00

EQUITY & LIABILITIES
Equity
  Share Capital                            1,215.00        1,215.00
  Other Equity                            69,585.00       58,985.00
-----------------------------------------------------------------------
Total Equity                              70,800.00       60,200.00

Non-Current Liabilities
  Borrowings                              52,400.00       56,800.00
  Lease Liabilities                        4,200.00        3,800.00
  Provisions                               8,600.00        7,900.00
  Deferred Tax Liabilities                 6,500.00        5,800.00
  Other Non-Current Liabilities            3,500.00        3,200.00
-----------------------------------------------------------------------
Total Non-Current Liabilities             75,200.00       77,500.00

Current Liabilities
  Borrowings                              18,600.00       16,200.00
  Trade Payables                          22,400.00       21,800.00
  Lease Liabilities (current)              1,200.00        1,100.00
  Other Current Liabilities                8,800.00        8,400.00
  Provisions                               4,000.00        4,400.00
-----------------------------------------------------------------------
Total Current Liabilities                 55,000.00       51,900.00
-----------------------------------------------------------------------
TOTAL EQUITY & LIABILITIES              2,01,000.00     1,89,600.00"""

    p3 = """## Cash Flow Statement (INR Crores)

Particulars                              FY 2024-25      FY 2023-24
-----------------------------------------------------------------------
A. Cash Flow from Operating Activities
   Profit Before Tax                      30,800.00       28,500.00
   Adjustments:
     Depreciation & Amortisation          12,800.00       11,600.00
     Finance Costs                         6,450.00        7,200.00
     Interest Income                      -1,200.00       -1,050.00
     Other Adjustments                       850.00          620.00
   Working Capital Changes:
     (Increase)/Decrease in Inventories   -2,200.00       -1,800.00
     (Increase)/Decrease in Receivables   -1,400.00         -600.00
     Increase/(Decrease) in Payables         600.00        1,200.00
   Tax Paid                               -7,200.00       -6,800.00
-----------------------------------------------------------------------
   Net Cash from Operations               39,500.00       38,870.00

B. Cash Flow from Investing Activities
   Purchase of PPE & Intangibles         -15,400.00      -18,200.00
   Sale of Investments                      1,200.00          800.00
   Interest Received                        1,200.00        1,050.00
   Other Investing Activities                -800.00         -500.00
-----------------------------------------------------------------------
   Net Cash from Investing               -13,800.00      -16,850.00

C. Cash Flow from Financing Activities
   Proceeds from Borrowings               12,000.00        8,500.00
   Repayment of Borrowings               -26,000.00      -22,400.00
   Dividends Paid                          -6,050.00       -5,400.00
   Finance Costs Paid                      -6,450.00       -7,200.00
   Lease Payments                          -1,300.00       -1,200.00
-----------------------------------------------------------------------
   Net Cash from Financing               -27,800.00      -27,700.00

Net Increase/(Decrease) in Cash            -2,100.00       -5,680.00
Cash at Beginning of Year                   6,200.00       11,880.00
Effect of Exchange Rate Changes             4,400.00            0.00
-----------------------------------------------------------------------
Cash at End of Year                         8,500.00        6,200.00

---
## Key Financial Ratios

Ratio                          FY 2024-25    FY 2023-24
----------------------------------------------------------
EBITDA                          51,250.00     46,500.00
EBITDA Margin                      22.04%        21.29%
PAT Margin                          9.93%         9.79%
Return on Equity (ROE)             32.63%        35.51%
Return on Capital Employed         22.80%        21.42%
Debt-to-Equity Ratio                1.12x         1.21x
Interest Coverage Ratio             5.84x         4.96x
Current Ratio                       1.15x         1.08x
Asset Turnover Ratio                1.16x         1.15x

---
## Auditor's Report
Opinion: UNMODIFIED (Clean opinion)
Auditor: M/s Deloitte Haskins & Sells LLP
Emphasis of Matter: None
Contingent Liabilities: Rs. 4,850 Crores (tax/legal disputes)"""

    create_pdf("tata_steel_annual_report_2025.pdf", [
        {"title": "Tata Steel — Profit & Loss FY2025", "content": p1},
        {"title": "Tata Steel — Balance Sheet FY2025", "content": p2},
        {"title": "Tata Steel — Cash Flow & Ratios FY2025", "content": p3},
    ])


# === 5. PORTFOLIO PERFORMANCE (NPA / Asset Quality) ===
def gen_portfolio():
    content_p1 = """## Tata Steel Limited
## Portfolio Performance & Asset Quality Report
## For the period ended 31st March 2025

---
## Note: Tata Steel is a manufacturing company, not a lending institution.
## This report covers the company's receivables portfolio, credit exposure
## to customers, and financial asset quality metrics.

---
## Receivables Portfolio Summary (INR Crores)

Category                              Amount        % of Total
-----------------------------------------------------------------
Standard Assets (Current)             12,640.00       89.01%
Special Mention Account (SMA-0)          850.00        5.99%
Special Mention Account (SMA-1)          420.00        2.96%
Special Mention Account (SMA-2)          148.00        1.04%
Non-Performing Assets (Gross)            142.00        1.00%
-----------------------------------------------------------------
Total Trade Receivables               14,200.00      100.00%

---
## NPA Classification

Particulars                          FY 2024-25     FY 2023-24
-----------------------------------------------------------------
Gross NPA                                142.00         168.00
Less: Provisions                          98.00         112.00
Net NPA                                   44.00          56.00
Gross NPA Ratio                           1.00%          1.31%
Net NPA Ratio                             0.31%          0.44%
Provision Coverage Ratio                 69.01%         66.67%

---
## Sector-wise Exposure (Trade Receivables)

Sector                               Amount       % Exposure
----------------------------------------------------------------
Automotive                           4,260.00       30.00%
Construction & Infrastructure        2,840.00       20.00%
Manufacturing (General)              2,130.00       15.00%
Oil & Gas / Energy                   1,420.00       10.00%
Government / PSU                     1,278.00        9.00%
Consumer Durables                      852.00        6.00%
Railways                               710.00        5.00%
Others                                 710.00        5.00%
----------------------------------------------------------------
Total                               14,200.00      100.00%"""

    content_p2 = """## Top Borrower / Customer Exposure

Sl.  Customer Group                    Exposure (Cr)  % of Total   Rating
---------------------------------------------------------------------------
1    Maruti Suzuki India Ltd               980.00       6.90%       AAA
2    Larsen & Toubro Ltd                   850.00       5.99%       AAA
3    Hyundai Motor India Ltd               720.00       5.07%       AA+
4    Tata Motors Ltd (Related Party)       680.00       4.79%       AA
5    Jindal Steel & Power Ltd              540.00       3.80%       AA-
6    NHAI (Government)                     520.00       3.66%       Sovereign
7    Indian Oil Corporation Ltd            480.00       3.38%       AAA
8    DLF Limited                           420.00       2.96%       AA
9    Mahindra & Mahindra Ltd               380.00       2.68%       AAA
10   Ashok Leyland Ltd                     340.00       2.39%       AA-

Top 10 Concentration:                    5,910.00      41.62%

---
## Restructured Assets
Total Restructured Receivables:          285.00 Crores
As % of Total Receivables:                2.01%
Standard Restructured:                   210.00 Crores
Sub-standard Restructured:               75.00 Crores

---
## Write-offs During the Year
Gross Write-offs:                         45.00 Crores
Recoveries from Written-off:             12.00 Crores
Net Write-offs:                           33.00 Crores

---
## Ageing of Trade Receivables (INR Crores)

Ageing Bucket               Outstanding    % of Total
--------------------------------------------------------
Not Due                       8,520.00       60.00%
0-30 days overdue             2,840.00       20.00%
31-60 days overdue            1,420.00       10.00%
61-90 days overdue              710.00        5.00%
91-180 days overdue             426.00        3.00%
181-365 days overdue            184.00        1.30%
Over 1 year                     100.00        0.70%
--------------------------------------------------------
Total                        14,200.00      100.00%

---
## Movement in Provision for Expected Credit Loss

Particulars                           Amount (Crores)
--------------------------------------------------------
Opening Balance (01-Apr-2024)              112.00
Add: Provisions made during the year        48.00
Less: Write-offs                            45.00
Less: Reversals                             17.00
--------------------------------------------------------
Closing Balance (31-Mar-2025)               98.00

---
Certified as accurate.
Head of Credit Risk Management
Date: 15-Apr-2025"""

    create_pdf("tata_steel_portfolio_performance_2025.pdf", [
        {"title": "Tata Steel — Portfolio Performance FY2025", "content": content_p1},
        {"title": "Tata Steel — Portfolio Performance (contd.)", "content": content_p2},
    ])


if __name__ == "__main__":
    gen_alm()
    gen_shareholding()
    gen_borrowing()
    gen_annual_report()
    gen_portfolio()
    print("\nAll 5 sample documents generated successfully!")
