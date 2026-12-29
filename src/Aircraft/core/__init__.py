import pygame as py


def click_cursor():
    py.mouse.set_cursor(11)

def standard_curs():
    py.mouse.set_cursor(0)

def invisible_cursor():
    py.mouse.set_visible(False)

def visible_cursor():
    py.mouse.set_visible(True)