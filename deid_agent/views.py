import os
import tempfile
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from django.http import HttpResponse, JsonResponse
from docx import Document
from googletrans import Translator
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
import csv
import json
from googletrans import Translator
from ai_deidentifier.blockchain import get_blockchain_data, blockchain

# Local utils
from .ocr_utils import extract_text_from_file, redact_image, redact_pdf
from .pii_utils import redact_text
from .blockchain_log import log_to_blockchain


def upload_document(request):
    """
    Handles file upload → OCR → PII redaction → translation → visual redaction (image/PDF) → blockchain logging
    """
    if request.method == "POST" and request.FILES.get("document"):
        uploaded_file = request.FILES["document"]
        selected_lang = request.POST.get("language", "none")

        # Restrict file types
        allowed_ext = [".jpg", ".jpeg", ".png", ".pdf"]
        if not any(uploaded_file.name.lower().endswith(ext) for ext in allowed_ext):
            return render(request, "upload.html", {"error": "Unsupported file format!"})

        fs = FileSystemStorage()
        file_path = fs.save(uploaded_file.name, uploaded_file)
        full_path = fs.path(file_path)

        try:
            # Step 1: OCR text extraction
            extracted_text = extract_text_from_file(full_path)

            # Step 2: PII Detection + Redaction
            redacted_text, entities = redact_text(extracted_text)

            # Step 2.5: Optional Translation
            translated_text = None
            if selected_lang != "none":
                translator = Translator()
                translated_text = translator.translate(redacted_text, src="en", dest=selected_lang).text

            # Step 3: Visual Redaction
            redacted_image_path = None
            redacted_pdf_path = None

            if uploaded_file.name.lower().endswith((".jpg", ".jpeg", ".png")):
                temp_redacted = os.path.join(tempfile.gettempdir(), f"redacted_{uploaded_file.name}")
                redacted_image_path = redact_image(full_path, temp_redacted)

            elif uploaded_file.name.lower().endswith(".pdf"):
                temp_redacted_pdf = os.path.join(tempfile.gettempdir(), f"redacted_{uploaded_file.name}")
                redacted_pdf_path = redact_pdf(full_path, temp_redacted_pdf)

            # Step 4: Blockchain Logging
            log_entry = {
                "original": extracted_text,
                "redacted": redacted_text,
                "pii_entities": entities,
                "language": selected_lang,
                "image_redacted": bool(redacted_image_path),
                "pdf_redacted": bool(redacted_pdf_path)
            }
            log_to_blockchain(log_entry)

            # Step 5: Render results
            return render(request, "upload.html", {
                "original_text": extracted_text,
                "redacted_text": redacted_text,
                "pii_entities": entities,
                "translated_text": translated_text,
                "log_entry": log_entry,
                "selected_lang": selected_lang,
                "redacted_image": os.path.basename(redacted_image_path) if redacted_image_path else None,
                "redacted_pdf": os.path.basename(redacted_pdf_path) if redacted_pdf_path else None
            })

        finally:
            # Always delete temp uploaded file
            if os.path.exists(full_path):
                os.remove(full_path)

    return render(request, "upload.html")


def download_redacted(request):
    """
    Exports redacted text as Word file (.docx)
    """
    redacted_text = request.GET.get("text", "")

    doc = Document()
    doc.add_heading("Redacted Document", level=1)
    doc.add_paragraph(redacted_text)

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    response["Content-Disposition"] = 'attachment; filename="redacted_output.docx"'
    doc.save(response)
    return response


def download_redacted_pdf(request):
    """
    Exports redacted text as PDF file
    """
    redacted_text = request.GET.get("text", "")

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    p.setFont("Helvetica", 12)
    y = height - 50
    for line in redacted_text.splitlines():
        p.drawString(50, y, line)
        y -= 20
        if y < 50:
            p.showPage()
            p.setFont("Helvetica", 12)
            y = height - 50

    p.save()
    buffer.seek(0)

    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="redacted_output.pdf"'
    return response


def view_blockchain(request):
    """Display blockchain ledger in a table view"""
    chain_data = get_blockchain_data()
    chain_valid = blockchain.is_chain_valid()
    return render(request, "blockchain.html", {
        "chain": chain_data,
        "is_valid": chain_valid
    })

def export_blockchain_json(request):
    """Export blockchain as JSON"""
    data = get_blockchain_data()
    return JsonResponse(data, safe=False, json_dumps_params={'indent': 2})

def export_blockchain_csv(request):
    """Export blockchain as CSV"""
    data = get_blockchain_data()

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="blockchain.csv"'

    writer = csv.writer(response)
    # headers
    writer.writerow(["Index", "Timestamp", "Action", "Data", "Hash", "Previous Hash"])

    # rows
    for block in data:
        writer.writerow([
            block["index"],
            block["timestamp"],
            block["action"],
            block["data"],
            block["hash"],
            block["previous_hash"],
        ])

    return response