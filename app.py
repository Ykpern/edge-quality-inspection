import math

def inspect(image, low=35, max_defect=0.1):
    values = [p for row in image for p in row]
    if not values:
        raise ValueError('Empty image')
    mean = sum(values) / len(values)
    contrast = math.sqrt(sum(((v - mean) ** 2 for v in values)) / len(values))
    ratio = sum((v < low for v in values)) / len(values)
    return {'mean': round(mean, 2), 'contrast': round(contrast, 2), 'defect_ratio': ratio, 'pass': ratio <= max_defect}
if __name__ == '__main__':
    print(inspect([[180, 180, 180], [180, 10, 180]]))
