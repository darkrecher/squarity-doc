class Building():
    def __init__(self, size, func_place_on_area):
        self.size = size
        self.func_place_on_area = func_place_on_area


class BuildingGroundBase(Building):
    def __init__(self, func_place_on_area):
        super().__init__((3, 3), func_place_on_area)


class BuildingDesacDome(Building):

    def __init__(self, func_place_on_area, rad_color):
        self.func_place_on_area_with_param_color = func_place_on_area
        self.rad_color = rad_color
        super().__init__((3, 3), self.func_place_on_area_with_no_color)

    # TODO: Ça, c'est sacrément tordu. Si on peut faire mieux, ce serait cool, quand même.
    def func_place_on_area_with_no_color(self, pos_upleft):
        self.func_place_on_area_with_param_color(pos_upleft, self.rad_color)
