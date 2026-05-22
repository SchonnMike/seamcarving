#!/usr/bin/env python3

from picture import Picture

class SeamCarver(Picture):
    def energy(self, i: int, j: int) -> float:
        '''
        Return the energy of pixel at column i and row j
        '''
        width = self.width()
        height = self.height()
        
        # Validate coordinates
        if not (0 <= i < width and 0 <= j < height):
            raise IndexError('Given coordinates are out of bounds')
        
        # Find neighbors
        right = self[ (i+1)%width , j ]
        left = self[ (i-1+width)%width, j ]
        bottom = self[ i, (j+1)%height ]
        top = self[ i, (j-1+height)%height ]

        # Calculate energy
        e = 0
        for c in range(3):
            e += (right[c] - left[c]) ** 2
            e += (bottom[c] - top[c]) ** 2
        return e ** (1/2)


    def find_vertical_seam(self) -> list[int]:
        '''
        Return a sequence of indices representing the lowest-energy
        vertical seam 
        '''
        inf = float('inf')
        width = self.width()
        height = self.height()
        
        # Get minimum energy required to reach each pixel
        energies_list = [[self.energy(col, 0) for col in range(width)]]
        for row in range(1, height):
            prev_row = energies_list[-1]
            current_row = []
            for col in range(width):
                top = prev_row[col]
                top_left = prev_row[col-1] if col-1 >= 0 else inf
                top_right = prev_row[col+1] if col+1 < width else inf
                current_row.append( self.energy(col, row) + min(top, top_left, top_right) )

            energies_list.append(current_row)
        
        # Get the endpoint for the seam
        last_row = energies_list[-1]
        min_col = last_row.index(min(last_row))
        
        # Backtrack to get the seam
        seam = []
        for row in range(height-1, -1, -1):
            seam.append(min_col)
            prev_row = energies_list[row-1]
            
            top = prev_row[min_col]
            top_left = prev_row[min_col-1] if min_col > 0 else inf
            top_right = prev_row[min_col+1] if min_col < width-1 else inf
            
            if top_left < top and top_left < top_right:
                min_col -= 1
            elif top_right < top and top_right < top_left:
                min_col += 1
        
        return seam[::-1]
        

    def find_horizontal_seam(self) -> list[int]:
        '''
        Return a sequence of indices representing the lowest-energy
        horizontal seam
        '''
        self.transpose_image()
        seam = self.find_vertical_seam()
        self.transpose_image()
        return seam


    def remove_vertical_seam(self, seam: list[int]):
        '''
        Remove a vertical seam from the picture
        '''
        height = self.height()
        width = self.width()
        
        # Validate seam
        if len(seam) != height:
            raise SeamError('Seam length does not match the height of the image')
        if width <= 1:
            raise SeamError('The dimensions of the image is too small to carve')
        for i in range(1, len(seam)):
            if abs(seam[i-1] - seam[i]) > 1:
                raise SeamError('The given seam is disconnected')
            if not (0 <= seam[i] < width):
                raise SeamError('The seam contains out-of-bound indices')
        
        # Shift pixels leftward to remove the seam
        for row in range(height):
            col = seam[row]
            for c in range(col, width-1):
                self[c, row] = self[c+1, row]
            del self[width-1, row]
                
        self._width -= 1


    def remove_horizontal_seam(self, seam: list[int]):
        '''
        Remove a horizontal seam from the picture
        '''
        self.transpose_image()
        try:
            self.remove_vertical_seam(seam)
            self.transpose_image()
        except SeamError:
            self.transpose_image()
            raise


    def transpose_image(self):
        '''
        Swap the picture's rows and columns (internal use only)
        '''
        
        # Swap the coordinates
        transposed = {(row, col): self[col, row] for col in range(self.width()) for row in range(self.height())}

        self.clear()
        self.update(transposed)

        # Swap dimensions to reflect the new coordinates
        self._width, self._height = self._height, self._width
        

class SeamError(Exception):
    pass
