## End to End project development steps

- step 1:
   Creating new virtual environment. <br>
   ```conda create -n flask_env python==3.13 -y```

- step 2:
   Activate the virtual environment <br>
   In cmd: ```conda activate flask_env``` <br>
   In gitbash: ```source activate flask_env```

- step 3:
   Create following file and folder structure:
   - ```app.py``` <br>
   - ```requirements.txt``` - for pre-requirements modules <br>
   - ```templates``` folder - for html files <br>
   - ```static``` folder - for styling files <br>
   - ```.gitignore``` <br>
   - ```README.md ``` <br>

- step 4:
   Install pre-requirement modules
   ```pip install -r requirements.txt```

- step 5:
   Implement basic home route in app.py and home page template

- step 6:
   Implement login route in app.py and login template