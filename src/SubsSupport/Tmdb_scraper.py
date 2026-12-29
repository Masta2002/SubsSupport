import re

from bs4 import BeautifulSoup
from twisted.internet.defer import DeferredList
from twisted.internet.threads import deferToThread

from . import _, __version__
from .e2_utils import fetch

DEBUG = False
TMDB_URL = "https://www.themoviedb.org"

# TMDB answers a browser identity from a script with 403
USER_AGENT = "SubsSupport/%s" % __version__


def _log(msg, error=False):
    if error or DEBUG:
        print("[TMDB] %s" % msg)


def build_headers():
    return {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": "en-US,en;q=0.9,ar-EG;q=0.8,ar;q=0.7",
        "Referer": TMDB_URL,
    }


def _movie_link(card):
    return card.select_one('a[href^="/movie/"]') or card.select_one('a[href^="/tv/"]') or card.find("a", class_="result")


def extract_title_from_card(card):
    title_span = card.select_one("h2 span")
    if title_span and title_span.get_text(strip=True):
        return title_span.get_text(strip=True)

    for tag in (card.find("h2"), _movie_link(card)):
        if tag:
            for span in tag.find_all("span", class_="title"):
                span.decompose()
            title = tag.get_text(strip=True)
            if title:
                return title

    img_tag = card.find("img", class_="poster")
    if img_tag and img_tag.has_attr("alt"):
        return img_tag["alt"]

    a_tag = _movie_link(card)
    if a_tag and a_tag.has_attr("href"):
        url_parts = a_tag["href"].split("/")
        if len(url_parts) > 2:
            title_part = url_parts[-1]
            if "-" in title_part:
                title_part = title_part.split("-", 1)[1]
            return title_part.replace("-", " ").title()
    return _("Unknown Title")


def extract_alternative_title(card):
    alt_title_span = card.find("span", class_="title")
    return alt_title_span.get_text(strip=True) if alt_title_span else None


def extract_poster_url(card):
    img_tag = card.find("img", class_="poster")
    if not img_tag or not img_tag.has_attr("src"):
        return None
    poster_url = img_tag["src"]
    for old in ("w94_and_h141_bestv2", "w130_and_h195_bestv2", "w94_and_h141_face", "w188_and_h282_face"):
        if old in poster_url:
            return poster_url.replace(old, "w220_and_h330_face")
    return poster_url


def extract_tmdb_id(card):
    a_tag = _movie_link(card)
    if a_tag and a_tag.has_attr("href"):
        match = re.search(r"/(?:movie|tv)/(\d+)", a_tag["href"])
        if match:
            return match.group(1)
    return None


def parse_search(html):
    soup = BeautifulSoup(html, "html.parser")
    # one card list per section (movies, tv, collections), TMDb puts the best matching section first, keep that order
    movie_cards = soup.select("div.media-card-list div.comp\\:media-card")
    _log("found %d results" % len(movie_cards))

    movies_data = []
    seen = set()  # a title can be in more than one section
    for index, card in enumerate(movie_cards, 1):
        try:
            a_tag = card.select_one('a[href^="/movie/"]') or card.select_one('a[href^="/tv/"]')
            if not a_tag or a_tag["href"] in seen:
                continue
            seen.add(a_tag["href"])
            movie = {"title": extract_title_from_card(card)}

            alt_title = extract_alternative_title(card)
            if alt_title:
                movie["alternative_title"] = alt_title
            movie["url"] = TMDB_URL + a_tag["href"]

            release_date = card.select_one("span.release_date")
            if release_date:
                movie["release_date"] = release_date.get_text(" ", strip=True)

            overview_p = card.select_one("div p")
            if overview_p and overview_p.get_text(" ", strip=True):
                movie["overview"] = overview_p.get_text(" ", strip=True)

            poster_url = extract_poster_url(card)
            if poster_url:
                movie["poster_url"] = poster_url
            if a_tag and a_tag.has_attr("data-media-type"):
                movie["media_type"] = a_tag["data-media-type"]
            if a_tag and a_tag.has_attr("data-media-adult"):
                movie["adult_content"] = a_tag["data-media-adult"] == "true"

            tmdb_id = extract_tmdb_id(card)
            if tmdb_id:
                movie["tmdb_id"] = tmdb_id
            movies_data.append(movie)
        except Exception as e:
            _log("cannot parse result %d: %s" % (index, e), True)
    return movies_data


def first_items(html, start, item, count):
    """The part of a page with the first items of a list: parsing the whole page of a long series takes several seconds on a box."""
    first = html.find(start) if html else -1
    if first < 0:
        return b""
    end = first
    for x in range(count):
        end = html.find(item, end + 1)
        if end < 0:
            return html[first:]
    return html[first:end]


def parse_image(html, size):
    """Url of the first image of a size from an images page (logos, posters)."""
    part = first_items(html, b'<section class="panel user_images', b"</li>", 1)
    image = part and BeautifulSoup(part, "html.parser").select_one('img[src*="%s"]' % size)
    return image["src"] if image else None


def parse_cast(html):
    cast = []
    for element in BeautifulSoup(first_items(html, b"<li data-order=", b"<li data-order=", 6), "html.parser").find_all("li", attrs={"data-order": True}):
        actor = {}
        name = element.select_one("div.info p a")
        if name:
            actor["name"] = name.get_text(strip=True)
        character = element.find("p", class_="character")
        if character:
            actor["character"] = character.get_text(strip=True)
        profile_img = element.find("img", class_="profile")
        if profile_img and profile_img.has_attr("src"):
            actor["profile_url"] = profile_img["src"].replace("w66_and_h66_face", "w132_and_h132_face")
        if actor.get("name"):
            cast.append(actor)
    return cast


def parse_details(pages):
    """Details from the fetched pages: main, logos, posters, cast (None when missing)."""
    if not pages[0]:
        return None
    soup = BeautifulSoup(pages[0], "html.parser")
    try:
        details = {}
        for key, tag, cls in (("title", "h2", "title"), ("tagline", "h3", "tagline"), ("release_date", "span", "release"), ("runtime", "span", "runtime")):
            found = soup.find(tag, class_=cls)
            if found:
                details[key] = found.get_text(strip=True)
        title = "title" not in details and soup.select_one("div.title h2")
        if title:
            for span in title.find_all("span"):  # release year
                span.decompose()
            details["title"] = title.get_text(" ", strip=True)

        overview = soup.find("div", class_="overview")
        if overview:
            details["overview"] = (overview.find("p") or overview).get_text(strip=True)

        genres = soup.find("span", class_="genres")
        if genres:
            details["genres"] = [genre.get_text(strip=True) for genre in genres.find_all("a")]

        rating = soup.find("div", class_="user_score_chart")
        if rating and rating.has_attr("data-percent"):
            details["rating"] = rating["data-percent"]

        poster = soup.find("img", class_="poster")
        if poster and poster.has_attr("src"):
            details["poster_url"] = poster["src"]

        for (key, size), html in zip(IMAGE_KINDS, pages[1:3]):
            image = parse_image(html, size)
            if image:
                details[key] = [image]
        cast = parse_cast(pages[3])
        if cast:
            details["cast"] = cast

        # <li class="profile"><p><a>name</a></p><p class="character">Director, Writer</p></li>
        directors = []
        for person in soup.select("ol.people.no_image li.profile"):  # crew, not the cast
            job = person.find("p", class_="character")
            name = person.find("a")
            if job and name and "director" in job.get_text(strip=True).lower():
                directors.append(name.get_text(strip=True))
        if directors:
            details["director"] = ", ".join(dict.fromkeys(directors))
        return details
    except Exception as e:
        _log("cannot parse details: %s" % e, True)
        return None


# details key, image size and page of the images sections
IMAGE_KINDS = (("logo_urls", "w500"), ("additional_poster_urls", "w220_and_h330_face"))


def _fetch(url, params=None):
    def failed(failure):
        _log("%s failed: %s" % (url, failure.getErrorMessage()), True)
        return failure
    return fetch(url, params, build_headers()).addErrback(failed)


def search_movies(title):
    """Deferred firing with the TMDB search results for a title."""
    return _fetch(TMDB_URL + "/search", {"query": title}).addCallback(lambda html: deferToThread(parse_search, html))


def movie_details(movie_url):
    """Deferred firing with the details of a movie/tv page (None when the page is not available)."""
    urls = [movie_url, movie_url + "/images/logos", movie_url + "/images/posters",
            movie_url + "/cast"]
    d = DeferredList([_fetch(url) for url in urls], consumeErrors=True)
    return d.addCallback(lambda results: deferToThread(parse_details, [html if ok else None for ok, html in results]))
