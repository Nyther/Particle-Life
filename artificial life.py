import sys
import random as rd
import pygame as pg
import pygame.gfxdraw

# Init
pg.init()


# Statics
screen_size = pg.display.get_desktop_sizes()[0]
surface = pg.display.set_mode(screen_size, pg.SCALED | pg.FULLSCREEN)
#surface = pg.display.set_mode((400, 400), pg.SCALED | pg.FULLSCREEN) # Forced small screen for testing

CLOCK = pg.time.Clock()
FPS = 60

W = surface.get_width()
H = surface.get_height()
SCREEN_RATIO = round(W / (H - 1))

particles = []

text_font = pg.font.Font(pg.font.match_font("cultivemono"), SCREEN_RATIO * 30)

# Settings
RANDOM = False
AMOUNT = 500
INTERACTION_RANGE = 40
RESISTANCE = 0.6

# Particle Class
class Particle():
	# Init Self
	def __init__(self, color : str) -> None:
		self.pos = pg.math.Vector2(rd.randint(0, W), rd.randint(0, H))
		self.vel = pg.math.Vector2(rd.randint(-10, 10), rd.randint(-10, 10))
		self.col = pg.Color(color)
	
	# Return a list of particles
	def create(amount : int, color : str | tuple) -> list:
		group = []
		for _ in range(amount):
			group.append(Particle(color = color))
		
		particles.extend(group)
		return group
	
	# Particle Rule
	def rule(particle_group1, particle_group2, gravity_force : float) -> None:
		if gravity_force == 0:
			return

		cell_size = INTERACTION_RANGE
		grid = {}

		for p in particle_group2:
			cell_x = int(p.pos.x // cell_size)
			cell_y = int(p.pos.y // cell_size)

			grid.setdefault((cell_x, cell_y), []).append(p)

		for particle1 in particle_group1:
			cell_x = int(particle1.pos.x // cell_size)
			cell_y = int(particle1.pos.y // cell_size)
			force = pg.math.Vector2(0, 0)

			for dx in (-1, 0, 1):
				for dy in (-1, 0, 1):
					neighbor_cell = (cell_x + dx, cell_y + dy)

					for particle2 in grid.get(neighbor_cell, []):
						if particle1 is particle2:
							continue

						distance_vector = particle1.pos - particle2.pos
						distance = distance_vector.length()

						if 0 < distance < 40:
							pull = gravity_force / distance
							force += pull * distance_vector


			particle1.vel = (particle1.vel + force) * RESISTANCE
			particle1.pos += particle1.vel
			
			if particle1.pos.x <= 0 or particle1.pos.x >= W:
				particle1.vel.reflect_ip((1, 0))
				particle1.pos.x = min(max(particle1.pos.x, 0), W)
			if particle1.pos.y <= 0 or particle1.pos.y >= H:
				particle1.vel.reflect_ip((0, 1))
				particle1.pos.y = min(max(particle1.pos.y, 0), H)


# Functions
# Draws all particles
def draw_particles():
	for particle in particles:
		rect = pg.Rect((0, 0), (5, 5))
		rect.center = particle.pos
		#pg.draw.rect(surface, particle.col, rect)
		#pygame.gfxdraw.box(surface, rect, particle.col)
		#pygame.gfxdraw.pixel(surface, int(particle.pos.x), int(particle.pos.y), particle.col)
		surface.set_at((int(particle.pos.x), int(particle.pos.y)), particle.col)


# Creating Particles
if RANDOM:
	particle_types = []
	for _ in range(rd.randint(3, 5)):
		color = tuple([rd.randint(0, 255) for x in range(3)])
		p = Particle.create(rd.randint(50, 150), color)
		particle_types.append(p)
else:
	yellow = Particle.create(AMOUNT, "yellow")
	green = Particle.create(AMOUNT, "green")
	red = Particle.create(AMOUNT, "red")

	yellow = set(yellow)
	green = set(green)
	red = set(red)

# Game Loop
while True:
	for ev in pg.event.get():
		
		# Exit
		if ev.type == pg.QUIT:
			sys.exit()
			pg.quit()
			
		# ESC to exit
		elif ev.type == pg.KEYDOWN:
			if ev.key == pg.K_ESCAPE:
				sys.exit()
				pg.quit()
	
	# Particle rules
	if RANDOM:
		for _ in range(rd.randint(3, 9)):
			Particle.rule(rd.choice(particle_types), rd.choice(particle_types), rd.uniform(-1,1))
	else:
		Particle.rule(yellow, yellow, -1)
		Particle.rule(green, green, 0.5)
		Particle.rule(yellow, green, -0.4)
		Particle.rule(green, yellow, -0.1)
		Particle.rule(red, yellow, -0.5)
		Particle.rule(red, green, 0.1)
		Particle.rule(green, red, -0.2)
		Particle.rule(yellow, red, 0.6)

	
	# Tick Tock
	CLOCK.tick(FPS)
	
	
	# Drawing
	surface.fill((10, 10, 10))
	
	draw_particles()
	
	fps_text = text_font.render(str(round(CLOCK.get_fps(), 2)), True, "white")
	surface.blit(fps_text, fps_text.get_rect(topleft = (10, 10)))

	particle_count_text = text_font.render(str(len(particles)), True, "white")
	surface.blit(particle_count_text, particle_count_text.get_rect(topright = (W-10, 10)))

	
	# End
	try:
		pg.display.flip()
	except:
		# closes the game when it cant update due to screen being locked or something else
		sys.exit()
		pg.quit()
		