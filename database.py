import flet as ft
from supabase import create_client, Client

URL_PROYECTO = "https://qajfypxdmvustacbrdah.supabase.co"
API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InFhamZ5cHhkbXZ1c3RhY2JyZGFoIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzMwMTczOTksImV4cCI6MjA4ODU5MzM5OX0.G8VR93OBuDFtQCo65lmWRZD2hc0Kd9VCIArE8BU6Y-A"
ID_SEDE_ACTUAL = "2461c1fa-0c03-43ce-8da8-b1040c5453f8" 

supabase: Client = create_client(URL_PROYECTO, API_KEY)