from django.urls import path
from . import views

urlpatterns = [
    path("", views.upload_document, name="upload_document"),
    path("download/", views.download_redacted, name="download_file"),
    path("download/pdf/", views.download_redacted_pdf, name="download_pdf"),

    path("blockchain/", views.view_blockchain, name="view_blockchain"),
    path("blockchain/export/json/", views.export_blockchain_json, name="export_blockchain_json"),
    path("blockchain/export/csv/", views.export_blockchain_csv, name="export_blockchain_csv"),
]
