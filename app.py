from fastapi import FastAPI,File,UploadFile,Form

from fastapi.middleware.cors import CORSMiddleware
import fitz
import base64
import markdown
import pymupdf4llm

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins="http://localhost:3000/",          
    allow_credentials=True,
    allow_methods=["*"],              
    allow_headers=["*"],
)



import unicodedata

import os
corrections = {
    "\ufffdon": "tion",    
    "\ufffdve": "ive",     
    "\ufffdme": "time",    
    "\ufffd": "ti",        
    "ﬁ": "fi",             
    "ﬂ": "fl"
}

def get_complete_a4_html(file_path):
    doc = fitz.open(file_path)
    
    md_pages = pymupdf4llm.to_markdown(file_path, page_chunks=True)
    
    final_html = ""
    
    for i, page_data in enumerate(md_pages):
       
        
       
        page_text = page_data['text']
        clean_text = unicodedata.normalize('NFKC', page_text)
            
        for bad, good in corrections.items():
            clean_text = clean_text.replace(bad, good)  
        html_content = markdown.markdown(clean_text, extensions=['tables'])
        final_html += html_content
        
        
       
        page_obj = doc[i]
        img_list = page_obj.get_images(full=True)
        
        
        
        for img in img_list:
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            
            
            encoded_img = base64.b64encode(image_bytes).decode("utf-8")
            final_html += f'<img src="data:image/{image_ext};base64,{encoded_img}" style="max-width:100%; height:auto; display:block; margin: 20px 0;" />'
        
  
    doc.close()
    return final_html

def convert_text_to_html(raw_text: str):
    
    clean_text = unicodedata.normalize('NFKC', raw_text)

    
    for bad, good in corrections.items():
        clean_text = clean_text.replace(bad, good)

    
    html_content = markdown.markdown(clean_text, extensions=['tables'])

    return html_content
@app.post("/parse_pdf")
async def parser(file:UploadFile=File(...)):
    try:
       temp_path = file.filename
       content = await file.read()
       with open(temp_path,"wb") as f:
           f.write(content)
       html_ready = get_complete_a4_html(temp_path)
    
       return {"html":html_ready}
            
    except Exception as e:
       return e
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.post("/parse_text")
async def parser(text:str=Form(...)):
    try:
      final_html = convert_text_to_html(text)
      return {"html":final_html}
       
    
      
            
    except Exception as e:
       return e
    


        