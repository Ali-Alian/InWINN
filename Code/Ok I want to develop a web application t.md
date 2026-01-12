
Ok I want to develop a web application that allows users to design their own doors.
The application should be able to generate a 3D model of the door based on the user's design.
bse of the applicatin is the following:
1. User can choose the wood type of the door.
2. User can choose the color of the door.
3. User can choose the design of the door.
4. User can choose the size of the door.
5. User can choose the thickness of the door.
6. User can choose the thickness of the frame.
7. User can choose the color of the frame.
8. User can choose the design of the frame.
the simple model for the door is saved in the folder Design/3D model/door_gltF/door.gltf
and the color is save in the folder Design/Color/Wood1.jpg, Design/Color/Wood2.jpg, Design/Color/Wood3.jpg Design/Color/Wood4.jpg, Design/Color/Wood5.jpg
for now there is no design but make sure you create a space for adding design in the future.
now about the application:
1. The application should be able to generate a 3D model of the door based on the user's design.
2. The application should be able to export the 3D model as a glTF file.
3. The application should be able to import the 3D model as a glTF file.
4. the appliaction should be have a just a simple room as a 3D model and the door should be placed in the room.
5. the Colors for the door and the for the frame should be able to be changed ceperately.
6. all the iamges and design which is in the future should be saved in the postgress database 
    Stores metadata only (User ID, Project Name, Dimensions, "Wood Choice ID", URLs to assets).
    No image data is stored in the database
    All assets (images, 3D models) are stored in the file system.
7. the backend 
    should be developed in python (Django) and using fastapi as backend 
    frontend should be developed in react (using Three.js or react-three-fiber for 3D model).
    Database should be connected to the backend using sqlalchemy.
8. the application should be able to be deployed on the cloud using docker and docker compose.
9. the application should be able to be accessed from the web using the domain name but for now we want to run it on the local machine.
now about the admin panel:
there should be a admin panel for the application which will be used to manage the application and the users and the projects.
adming should be able to add and remove the colors and the designs and the 3D models and the users and the projects.
adming should be able to see if the which user selected which door design and colors and the size of the door.
all the user should create an account and login to the application. 
and to create an account user should provide the following information:
- full name
- email (unique)
- password
- confirm password
- phone number
- accept the terms and conditions
- accept the privacy policy





