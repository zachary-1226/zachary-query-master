import inspect
from types import FunctionType
from typing import Dict

from fastapi import HTTPException, Query
from pydantic import BaseModel, ValidationError, VERSION

# 判定是否为 Pydantic V2
IS_V2 = VERSION.startswith("2.")

class QueryParam():
    @classmethod
    def params(_class: BaseModel):
        """
        Turns this schema into a parseable dependency for FastAPI.
        """
        name = f"{_class.__name__}QP"
        names = []
        annotations: Dict[str, type] = {}
        defaults = []
        
        if IS_V2:
            # Pydantic V2 处理逻辑
            fields = _class.model_fields
            for field_name, field_info in fields.items():
                names.append(field_name)
                annotations[field_name] = field_info.annotation
                defaults.append(Query(field_info.default, description=field_info.description))
        else:
            # Pydantic V1 处理逻辑
            fields = _class.__fields__
            for field_name, field_model in fields.items():
                names.append(field_name)
                annotations[field_name] = field_model.outer_type_
                defaults.append(Query(field_model.default, description=field_model.field_info.description))
                
        code = inspect.cleandoc('''
        def %s(%s):
            try:
                return %s(%s)
            except ValidationError as e:
                errors = e.errors()
                for error in errors:
                    # 确保 loc 是 tuple 格式
                    error['loc'] = ('query',) + tuple(error['loc'])
                raise HTTPException(422, detail=errors)
        ''' % (
            name, ', '.join(names), _class.__name__,
            ', '.join(['%s=%s' % (name, name) for name in names])))

        compiled = compile(code, 'string', 'exec')
        env = {_class.__name__: _class}
        env.update(**globals())
        new_class = FunctionType(compiled.co_consts[0], env, name)
        new_class.__annotations__ = annotations
        new_class.__defaults__ = (*defaults,)
        return new_class

    def to_url(self):
        """
        Transforms the query params into a encoded URL component.
        """
        instance: BaseModel = self
        if IS_V2:
            data = instance.model_dump(exclude_unset=True)
        else:
            data = instance.dict(exclude_unset=True)
            
        params = [
            f'{name}={value}' for name, value in data.items()
        ]
        return f"?{'&'.join(params)}" if len(params) > 0 else None
