import numpy as np

def ball_properties(draws_without_date, scan_depth = 28):
    # Initialize ball properties dictionary
    ball_properties_list = []

    # Iterate over each draw
    for current_draw_index in range(len(draws_without_date)):
        # Initialize ball properties for the current draw
        ball_properties = {ball_value: {'ecart': np.nan, 'frequence': 0} for ball_value in range(1, 71)}  # Assuming ball values range from 1 to 80

        # Calculate 'ecart' for each ball value
        for ball_value in range(1, 71):
            last_draw_index = -1
            # Look back from the current draw to find the last occurrence of the ball value
            for i in range(current_draw_index, -1, -1):
                if ball_value in draws_without_date[i]:
                    last_draw_index = i
                    break
            if last_draw_index == -1:
                ball_properties[ball_value]['ecart'] = 3.5  # Or some default value if never drawn
            else:
                ball_properties[ball_value]['ecart'] = current_draw_index - last_draw_index

        # Calculate frequency in the last 28 draws
        start_index = max(0, current_draw_index - scan_depth)
        recent_draws = draws_without_date[start_index:current_draw_index]
        for draw in recent_draws:
            for ball in draw:
                ball_properties[ball]['frequence'] += 1

        # Normalize frequency to percentage
        for ball_value in range(1, 71):
            ball_properties[ball_value]['frequence'] = (ball_properties[ball_value]['frequence'] / scan_depth) * 100

        # Append the ball properties for the current draw to the list
        ball_properties_list.append(ball_properties)

    # ball_properties_list now contains the ecart and frequency for each draw
    return ball_properties_list
