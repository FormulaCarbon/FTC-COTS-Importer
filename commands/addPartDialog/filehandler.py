from urllib.request import urlretrieve
import os, shutil
import zipfile

TEMP_FOLDER_PATH = f'{os.path.dirname(os.path.abspath(__file__))}/temp/'

def download_file(link: str, name: str) -> str:
    try:
        urlretrieve(link, name)
        return 'success'
    except Exception as e:
        return str(e)
    
def unzip(path: str) -> str:
    
    with zipfile.ZipFile(path, 'r') as zipf:
        for file in zipf.infolist():
            if not file.is_dir():
                fpath = zipf.extract(file, os.path.dirname(path))
                break
            
    os.replace(fpath, f"{os.path.splitext(path)[0]}.step")
    os.remove(path)
    return f"{os.path.splitext(path)[0]}.step"
    
def clear_temp():
    for item in os.listdir(TEMP_FOLDER_PATH):
        path = os.path.join(TEMP_FOLDER_PATH, item)
        if os.path.isdir(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
    
if __name__ == '__main__':
    download_file('https://www.gobilda.com/content/step_files/2303-4008-0020.zip', f'{os.path.dirname(os.path.abspath(__file__))}/temp/test.zip')
    print(unzip("C:\\Users\\scigu\\AppData\\Roaming\\Autodesk\\Autodesk Fusion 360\\API\\AddIns\\FTC Parts Library\\commands\\addPartDialog\\temp\\test.zip"))
    #clear_temp()