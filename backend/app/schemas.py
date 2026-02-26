from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    phone_number: Optional[str] = None
    company_name: Optional[str] = None
    default_delivery_address: Optional[str] = None

class UserCreate(UserBase):
    password: str
    confirm_password: str
    accept_terms: bool
    accept_privacy: bool

class ProfileUpdate(BaseModel):
    full_name: str
    phone_number: Optional[str] = None
    company_name: Optional[str] = None
    default_delivery_address: Optional[str] = None

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str
    confirm_password: str

class VerifyEmailRequest(BaseModel):
    token: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: Optional[bool] = False
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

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

class ProjectBase(BaseModel):
    name: str
    wood_id: Optional[int] = None
    door_color_url: Optional[str] = None
    door_design_id: Optional[int] = None
    door_width: float = 1.5
    door_height: float = 2.2
    door_thickness: float = 0.05
    frame_design_id: Optional[int] = None
    frame_color_url: Optional[str] = None
    frame_thickness: float = 0.1
    model_3d_id: Optional[int] = None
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
    status: str
    rejection_reason: Optional[str] = None
    approved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ProjectWithUser(ProjectResponse):
    user_email: str
    user_name: str
    
    class Config:
        from_attributes = True

class PaginatedProjects(BaseModel):
    total: int
    items: List[ProjectWithUser]