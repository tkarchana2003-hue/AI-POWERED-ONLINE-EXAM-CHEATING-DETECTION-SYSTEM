import re
import os


def parse_question_paper(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    text = ""

    if ext == '.txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
    elif ext == '.pdf':
        text = _parse_pdf(file_path)
    elif ext == '.docx':
        text = _parse_docx(file_path)
    else:
        return []

    return _extract_mcq(text)


def _parse_pdf(file_path):
    try:
        import PyPDF2
        text = ""
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    except ImportError:
        try:
            import pdfplumber
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
            return text
        except ImportError:
            return ""


def _parse_docx(file_path):
    try:
        from docx import Document
        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs)
    except ImportError:
        return ""


def _extract_mcq(text):
    questions = []
    blocks = re.split(r'(?=Q\.?\s*\d+[\s.:]|Question\s*\d+[\s.:]|\d+[\)\.]\s)', text.strip())

    for block in blocks:
        block = block.strip()
        if not block or len(block) < 20:
            continue

        lines = [l.strip() for l in block.split('\n') if l.strip()]

        question_text = ""
        options = {}
        correct = None

        for line in lines:
            lower = line.lower()

            if re.match(r'^(a[\)\.])', line) or lower.startswith('a)'):
                options['A'] = re.sub(r'^[aA][\)\.]\s*', '', line, count=1).strip()
            elif re.match(r'^(b[\)\.])', line) or lower.startswith('b)'):
                options['B'] = re.sub(r'^[bB][\)\.]\s*', '', line, count=1).strip()
            elif re.match(r'^(c[\)\.])', line) or lower.startswith('c)'):
                options['C'] = re.sub(r'^[cC][\)\.]\s*', '', line, count=1).strip()
            elif re.match(r'^(d[\)\.])', line) or lower.startswith('d)'):
                options['D'] = re.sub(r'^[dD][\)\.]\s*', '', line, count=1).strip()
            elif re.search(r'(answer|correct|ans)[\s.:]*(option\s*)?([a-dA-D])', line):
                m = re.search(r'([a-dA-D])', line.split(':')[-1] if ':' in line else line)
                if m:
                    correct = m.group(1).upper()
            else:
                if not question_text:
                    q_clean = re.sub(r'^(Q\.?\s*\d+[\s.:]*|Question\s*\d+[\s.:]*|\d+[\)\.]\s*)', '', line, count=1).strip()
                    if q_clean:
                        question_text = q_clean
                elif not options:
                    if question_text:
                        question_text += " " + line

        if question_text and len(options) >= 2:
            questions.append({
                'question_text': question_text,
                'option_a': options.get('A', ''),
                'option_b': options.get('B', ''),
                'option_c': options.get('C', ''),
                'option_d': options.get('D', ''),
                'correct_option': correct or 'A'
            })

    return questions
