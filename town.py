"""A skill is a file whose frame(scene, t) returns one picture."""
import animate

def frame(scene, t):
    animate.TITLE = scene.get("text", "")
    return animate.frame(t)
