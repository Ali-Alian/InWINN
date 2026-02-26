from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    phone_number = Column(String(20))
    
    company_name = Column(String(255), nullable=True)
    default_delivery_address = Column(Text, nullable=True)
    
    reset_token = Column(String(255), nullable=True, index=True)
    reset_token_expires = Column(DateTime(timezone=True), nullable=True)
    
    # EMAIL VERIFICATION FIELDS
    email_verified = Column(Boolean, default=False)
    verification_token = Column(String(255), nullable=True, index=True)
    
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    projects = relationship("Project", back_populates="user")

class Wood(Base):
    __tablename__ = "woods"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    texture_url = Column(String(500), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class DoorDesign(Base):
    __tablename__ = "door_designs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    design_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class FrameDesign(Base):
    __tablename__ = "frame_designs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    design_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Model3D(Base):
    __tablename__ = "models_3d"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    model_url = Column(String(500), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    
    company_name = Column(String(255), nullable=True)
    client_full_name = Column(String(255), nullable=True)
    client_phone = Column(String(50), nullable=True)
    quantity = Column(Integer, default=1)
    delivery_method = Column(String(50), default="pickup")
    delivery_address = Column(Text, nullable=True)
    
    status = Column(String(50), default="pending")
    rejection_reason = Column(Text, nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    
    wood_id = Column(Integer, ForeignKey("woods.id"))
    door_color_url = Column(String(500))
    door_design_id = Column(Integer, ForeignKey("door_designs.id"))
    door_width = Column(Float, default=0.9)
    door_height = Column(Float, default=2.1)
    door_thickness = Column(Float, default=0.04)
    
    frame_design_id = Column(Integer, ForeignKey("frame_designs.id"))
    frame_color_url = Column(String(500))
    frame_thickness = Column(Float, default=0.1)
    
    model_3d_id = Column(Integer, ForeignKey("models_3d.id"))
    exported_gltf_url = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="projects")
    wood = relationship("Wood")
    door_design = relationship("DoorDesign")
    frame_design = relationship("FrameDesign")
    model_3d = relationship("Model3D")