from krita import Krita
from .extension import AnimationFrameActionsExtension

Krita.instance().addExtension(AnimationFrameActionsExtension(Krita.instance()))
