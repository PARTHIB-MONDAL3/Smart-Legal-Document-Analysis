from docx import Document

def create_contract():
    doc = Document()
    doc.add_heading('SAMPLE SERVICE AGREEMENT', 0)

    doc.add_heading('1. PARTIES', level=1)
    doc.add_paragraph(
        'This Agreement is made between "Client Name" (Client) and "Provider Name" (Provider).'
    )

    doc.add_heading('2. SERVICES', level=1)
    doc.add_paragraph(
        'Provider agrees to deliver software development services as described in the attached Statement of Work.'
    )

    doc.add_heading('3. CONFIDENTIALITY', level=1)
    doc.add_paragraph(
        'Both parties agree to keep all proprietary information confidential for a period of 5 years.'
    )

    doc.add_heading('4. TERMINATION', level=1)
    doc.add_paragraph(
        'Either party may terminate this agreement with 30 days written notice.'
    )

    doc.save('sample_contract.docx')
    print("sample_contract.docx created.")

if __name__ == "__main__":
    create_contract()
