from pydantic import AfterValidator, BaseModel, EmailStr, Field, StringConstraints, model_validator
from typing import Annotated, Literal, Optional, List
from datetime import datetime

# What people may write. The lengths are those of the columns in models.py, and a text never
# contains the character 0, because PostgreSQL can't store it.
def text(longest, shortest=0):
    return Annotated[str, StringConstraints(strip_whitespace=True, min_length=shortest, max_length=longest, pattern=r"^[^\x00]*$")]

Name = text(255, shortest=1)
Phone = text(20)
LongText = text(2000)
Password = Annotated[str, StringConstraints(min_length=8, max_length=128, pattern=r"^[^\x00]*$")]
Color = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500, pattern=r"^(#[0-9A-Fa-f]{6}|/design/[^\x00]+)$")]

class ProfileUpdate(BaseModel):
    full_name: Name
    phone_number: Optional[Phone] = None
    company_name: Optional[text(255)] = None
    default_delivery_address: Optional[LongText] = None

class UserCreate(ProfileUpdate):
    email: Annotated[EmailStr, AfterValidator(str.lower)]
    password: Password
    confirm_password: str
    accept_terms: bool
    accept_privacy: bool

class LanguageUpdate(BaseModel):
    language: Literal["en", "ar", "fa"]

class EmailRequest(BaseModel):
    email: EmailStr

class DeleteAccountRequest(BaseModel):
    password: str

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: Password
    confirm_password: str

class VerifyEmailRequest(BaseModel):
    token: str

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    phone_number: Optional[str] = None
    company_name: Optional[str] = None
    default_delivery_address: Optional[str] = None
    is_active: bool
    is_admin: Optional[bool] = False
    language: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class CatalogName(BaseModel):
    """The name of a design or color. Arabic and Persian can be missing, then the English one is shown."""
    name: str
    name_ar: Optional[str] = None
    name_fa: Optional[str] = None

    class Config:
        from_attributes = True

class WoodBase(CatalogName):
    texture_url: str

class WoodCreate(BaseModel):
    name: text(100, shortest=1)
    name_ar: Optional[text(100)] = None
    name_fa: Optional[text(100)] = None
    texture_url: Color

class WoodResponse(WoodBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class DoorDesignBase(CatalogName):
    design_url: Optional[str] = None

class DoorDesignCreate(DoorDesignBase):
    name: text(100, shortest=1)
    name_ar: Optional[text(100)] = None
    name_fa: Optional[text(100)] = None
    design_url: Optional[text(500)] = None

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
    name: text(100, shortest=1)
    design_url: Optional[text(500)] = None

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
    name: text(100, shortest=1)
    model_url: text(500, shortest=1)

class Model3DResponse(Model3DBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class ProjectCreate(BaseModel):
    """What a customer may send. An edited request is checked in the same way.

    Designs, colors and sizes are checked in routers/projects.py.
    """
    name: text(255) = ""
    company_name: Name
    client_full_name: Name
    client_phone: text(50, shortest=1)
    quantity: Annotated[int, Field(ge=1, le=10)] = 1
    delivery_method: Literal["pickup", "delivery"] = "pickup"
    delivery_address: Optional[LongText] = None

    door_design_id: int
    door_color_url: str
    frame_color_url: str
    wood_id: Optional[int] = None
    frame_design_id: Optional[int] = None
    model_3d_id: Optional[int] = None
    door_width: float = 0.8
    door_height: float = 2.1
    door_thickness: float = 0.045
    frame_thickness: float = 0.15

    @model_validator(mode="after")
    def delivery_needs_an_address(self):
        if self.delivery_method == "delivery" and not self.delivery_address:
            raise ValueError("delivery needs an address")
        return self

class ProjectResponse(BaseModel):
    # Plain types, because older requests can hold values that are not allowed any more
    name: str
    wood_id: Optional[int] = None
    door_color_url: Optional[str] = None
    door_design_id: Optional[int] = None
    door_width: Optional[float] = None
    door_height: Optional[float] = None
    door_thickness: Optional[float] = None
    frame_design_id: Optional[int] = None
    frame_color_url: Optional[str] = None
    door_design: Optional[CatalogName] = None
    door_color: Optional[CatalogName] = None
    frame_color: Optional[CatalogName] = None
    frame_thickness: Optional[float] = None
    model_3d_id: Optional[int] = None
    company_name: Optional[str] = None
    client_full_name: Optional[str] = None
    client_phone: Optional[str] = None
    quantity: Optional[int] = None
    delivery_method: Optional[str] = None
    delivery_address: Optional[str] = None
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

class PaginatedProjects(BaseModel):
    total: int
    items: List[ProjectWithUser]

class PaginatedUsers(BaseModel):
    total: int
    items: List[UserResponse]

class ProjectStatusUpdate(BaseModel):
    """InWinn's answer. It is final."""
    status: Literal["approved", "rejected"]
    comment: Optional[LongText] = None

    @model_validator(mode="after")
    def rejecting_needs_a_reason(self):
        if self.status == "rejected" and not self.comment:
            raise ValueError("please write the reason for the customer")
        return self
