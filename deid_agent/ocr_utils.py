import os
import cv2
import easyocr
import numpy as np
import fitz  # PyMuPDF for PDF handling

# Initialize OCR reader once
reader = easyocr.Reader(['en'], gpu=False)


def extract_text_from_file(file_path):
    """
    Extracts text from image or PDF using EasyOCR
    """
    text_output = ""

    if file_path.lower().endswith((".jpg", ".jpeg", ".png")):
        # OCR on image
        results = reader.readtext(file_path, detail=0)
        text_output = " ".join(results)

    elif file_path.lower().endswith(".pdf"):
        # OCR on each page of PDF
        doc = fitz.open(file_path)
        page_texts = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            pix = page.get_pixmap()
            img_path = f"temp_page_{page_num}.png"
            pix.save(img_path)

            results = reader.readtext(img_path, detail=0)
            page_texts.append(" ".join(results))

            os.remove(img_path)  # cleanup
        text_output = "\n".join(page_texts)

    return text_output


def redact_image(input_path, output_path):
    """
    Redacts sensitive visual info from image (faces, QR codes)
    Saves redacted image to output_path
    """
    image = cv2.imread(input_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # ---- FACE DETECTION ----
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4)

    for (x, y, w, h) in faces:
        face_region = image[y:y+h, x:x+w]
        face_region = cv2.GaussianBlur(face_region, (99, 99), 30)
        image[y:y+h, x:x+w] = face_region

    # ---- QR CODE DETECTION ----
    qr_detector = cv2.QRCodeDetector()
    data, points, _ = qr_detector.detectAndDecode(gray)
    if points is not None:
        points = points[0].astype(int)
        cv2.fillPoly(image, [points], (0, 0, 0))  # mask QR with black box

    cv2.imwrite(output_path, image)
    return output_path


def redact_pdf(input_pdf, output_pdf):
    """
    Redacts faces & QR codes inside a PDF (page images).
    Saves a new redacted PDF.
    """
    doc = fitz.open(input_pdf)

    for page_num in range(len(doc)):
        page = doc[page_num]

        # Render page as image
        pix = page.get_pixmap()
        img_path = f"temp_page_{page_num}.png"
        pix.save(img_path)

        # Redact image
        redacted_img_path = f"redacted_page_{page_num}.png"
        redact_image(img_path, redacted_img_path)

        # Replace page with redacted image
        rect = page.rect
        page.insert_image(rect, filename=redacted_img_path)

        # Cleanup
        os.remove(img_path)
        os.remove(redacted_img_path)

    doc.save(output_pdf)
    doc.close()
    return output_pdf
