from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

output_path = 'to get send email.pdf'
text = '''

To get your agent sending emails, you can't use your regular Gmail password—Google blocked that years ago for security. Instead, you need a 16-character "App Password."

Follow these steps to get it:

1. Enable 2-Step Verification
Google won't let you create an App Password unless your account is extra secure.

Go to your Google Account Settings.

On the left sidebar, click Security.

Under the section "How you sign in to Google," make sure 2-Step Verification is turned ON. If it’s off, follow the prompts to set it up with your phone.

2. Generate the App Password
Once 2-Step Verification is on, stay in the Security tab.

In the search bar at the top of the page, type "App passwords" and click on the result. (Alternatively, go directly to myaccount.google.com/apppasswords).

App Name: Type something like "Falcon AI" or "Python Script."

Click Create.

A window will pop up with a 16-character code (e.g., abcd efgh ijkl mnop). Copy this immediately.
'''
def text_to_pdf(text: str, output_path: str):
    """
    Converts a text string into a PDF file with basic text wrapping.
    """
    try:
        c = canvas.Canvas(output_path, pagesize=letter)
        width, height = letter
        
        # Set font and size
        c.setFont("Helvetica", 10)
        
        # Create a text object for better line handling
        text_obj = c.beginText(50, height - 50)
        text_obj.setLeading(14) # Space between lines
        
        # Split text by lines to preserve your paragraphs
        lines = text.split("\n")
        
        for line in lines:
            # Basic character-based wrapping (approx 90 chars for letter size)
            if len(line) > 90:
                # This breaks long lines into smaller chunks
                chunks = [line[i:i+90] for i in range(0, len(line), 90)]
                for chunk in chunks:
                    text_obj.textLine(chunk)
            else:
                text_obj.textLine(line)
            
            # Check for page overflow
            if text_obj.getY() < 50:
                c.drawText(text_obj)
                c.showPage()
                text_obj = c.beginText(50, height - 50)
                text_obj.setFont("Helvetica", 10)
                text_obj.setLeading(14)

        c.drawText(text_obj)
        c.save()
        return f"✅ PDF created successfully at: {os.path.abspath(output_path)}"
    
    except Exception as e:
        return f"❌ Error: {e}"

print(text_to_pdf(text = text,output_path= output_path))