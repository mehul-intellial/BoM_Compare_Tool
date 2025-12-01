from django.shortcuts import render
import pandas as pd
from openpyxl import load_workbook
from docx import Document
import PyPDF2

def parse_file(file):
    """
    Parses the uploaded file and returns a pandas DataFrame.
    """
    if file.name.endswith('.xlsx'):
        df = pd.read_excel(file)
        df = df.dropna(how='all')
    elif file.name.endswith('.csv'):
        df = pd.read_csv(file)
        df = df.dropna(how='all')
    elif file.name.endswith('.docx'):
        document = Document(file)
        table = document.tables[0]
        data = []
        for i, row in enumerate(table.rows):
            row_data = [cell.text for cell in row.cells]
            if any(row_data):
                data.append(row_data)
        df = pd.DataFrame(data)
        df = df.dropna(how='all')
    elif file.name.endswith('.pdf'):
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        # This is a very basic PDF parsing. It might need to be improved based on the PDF structure.
        # For now, we assume the PDF contains a table that can be parsed from the text.
        # This part is complex and might require a more advanced library or approach.
        # For this example, we will just return an empty dataframe for PDF.
        df = pd.DataFrame()
    elif file.name.endswith('.txt'):
        df = pd.read_csv(file, delimiter='\t') # Assuming tab-separated values for TXT
        df = df.dropna(how='all')
    else:
        # Handle other file formats or raise an error
        df = pd.DataFrame()
    return df

def upload_files(request):
    if request.method == 'POST':
        master_bom_file = request.FILES.get('master_bom')
        target_bom_files = request.FILES.getlist('target_bom')

        if not master_bom_file:
            return render(request, 'bom_compare/upload.html', {'error': 'Master BOM file is required.'})

        master_bom_df = parse_file(master_bom_file)

        comparison_results = []
        for target_file in target_bom_files:
            target_bom_df = parse_file(target_file)
            # For now, we will just display the contents of the master and target files.
            # The actual comparison logic will be implemented in the next step.
            comparison_results.append({
                'target_filename': target_file.name,
                'master_bom': master_bom_df.to_html(classes='table table-striped', index=False),
                'target_bom': target_bom_df.to_html(classes='table table-striped', index=False),
            })

        return render(request, 'bom_compare/results.html', {'comparison_results': comparison_results})

    return render(request, 'bom_compare/upload.html')
