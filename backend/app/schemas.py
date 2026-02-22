from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    phone_number: Optional[str] = None

class UserCreate(UserBase):
    password: str
    confirm_password: str
    accept_terms: bool
    accept_privacy: bool

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: Optional[bool] = False
    created_at: datetime
    
    class Config:
        from_attributes = True

# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Wood schemas
class WoodBase(BaseModel):
    name: str
    texture_url: str

class WoodCreate(WoodBase):
    pass

class WoodResponse(WoodBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Design schemas
class DoorDesignBase(BaseModel):
    name: str
    design_url: Optional[str] = None

class DoorDesignCreate(DoorDesignBase):
    pass

class DoorDesignResponse(DoorDesignBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class FrameDesignBase(BaseModel):
    name: str
    design_url: Optional[str] = None

class FrameDesignCreate(FrameDesignBase):
    pass

class FrameDesignResponse(FrameDesignBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# 3D Model schemas
class Model3DBase(BaseModel):
    name: str
    model_url: str

class Model3DCreate(Model3DBase):
    pass

class Model3DResponse(Model3DBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Project schemas - UPDATED
class ProjectBase(BaseModel):
    name: str
    wood_id: Optional[int] = None
    door_color_url: Optional[str] = None
    door_design_id: Optional[int] = None
    door_width: float = 1.5  # CHANGED from 0.9
    door_height: float = 2.2  # CHANGED from 2.1
    door_thickness: float = 0.05  # CHANGED from 0.04
    frame_design_id: Optional[int] = None
    frame_color_url: Optional[str] = None
    frame_thickness: float = 0.1
    model_3d_id: Optional[int] = None
    # NEW CLIENT FIELDS
    company_name: Optional[str] = None
    client_full_name: Optional[str] = None
    client_phone: Optional[str] = None
    quantity: int = 1
    delivery_method: Optional[str] = None
    delivery_address: Optional[str] = None

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(ProjectBase):
    name: Optional[str] = None
    door_width: Optional[float] = None
    door_height: Optional[float] = None
    door_thickness: Optional[float] = None

class ProjectResponse(ProjectBase):
    id: int
    user_id: int
    exported_gltf_url: Optional[str] = None
    # NEW STATUS FIELDS
    status: str
    rejection_reason: Optional[str] = None
    approved_at: Optional[datetime] = None
    rejected_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True