from pydantic import BaseModel, ConfigDict, model_validator


class SchemaBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class ReadSchema(SchemaBase):
    model_config = ConfigDict(
        from_attributes=True,
        str_strip_whitespace=True,
    )


class UpdateSchema(SchemaBase):
    @model_validator(mode="after")
    def validate_not_empty(self):
        if not self.model_fields_set:
            raise ValueError("Необходимо передать хотя бы одно поле")

        return self
